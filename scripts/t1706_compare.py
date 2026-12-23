"""T1706 comparison with T1686, after the blind push. Usage: t1706_compare.py <dl> <outdir>

Uses this recount's loader and cells. Reads T1686's committed JSON only to compare."""
import csv, json, math, random, re, sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import repeat
from operator import truediv
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1706_recount as R

ROOT = Path(__file__).resolve().parents[1]
GC_I = [("aiin","ain",612,157),("aiir","air",30,83),("daiin","dain",506,135),("kaiin","kain",83,64),
    ("okaiin","okain",164,115),("otaiin","otain",124,85),("qokaiin","qokain",197,228),("qotaiin","qotain",67,56)]
GC_E = [("cheedy","chedy",57,479),("cheey","chey",177,329),("keedy","kedy",60,50),("okeedy","okedy",88,105),
    ("okeey","okey",133,47),("oteedy","otedy",85,126),("oteey","otey",98,41),("qokeedy","qokedy",263,231),
    ("qokeey","qokey",255,86),("qoteedy","qotedy",61,84),("sheedy","shedy",83,407),("sheey","shey",139,268)]

def load_gc(dl):
    table = json.loads((ROOT / "results/t442/t442b_tables.json").read_text())["GC"]
    pages = R.read(Path(dl) / "ivtff" / "GC2a-n.txt")
    side = {w: (c, (a, b), l) for c, t in (("e", GC_E), ("i", GC_I)) for a, b, _, _ in t
            for w, l in ((a, 1), (b, 0))}
    strata, words, sizes = defaultdict(list), Counter(), {}
    nlines = nmid = 0
    for pid, (lang, sec, lines) in pages.items():
        full = []
        for flag, typ, raw in lines:
            if typ != "P":
                continue
            s = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", raw).replace("{", "").replace("}", "")
            if not ("<$>" in raw or "<->" in raw or "<~>" in raw):
                full.append(sum(1 for w in re.split(r"[.,]", re.sub(r"<[^>]*>", "", s)) if re.search(r"\S", w)))
            if flag not in "@+":
                continue
            s = re.sub(r"<[^>]*>", "", s.replace("<->", ".").replace("<~>", "."))
            kept = []
            for tok in re.split(r"[.,]", s):
                units = re.findall(r"@\d{3};|\S", tok)
                if not units:
                    continue
                w = "".join(table.get(u, "?") for u in units).replace("'", "")
                native = "".join("@" if len(u) > 1 else u for u in units)
                if "?" not in w and "?" not in native and "!" not in native:
                    kept.append(w)
            if len(kept) < 4:
                continue
            nlines += 1
            n = len(kept)
            for i in range(1, n - 1):
                nmid += 1
                words[kept[i]] += 1
                if kept[i] in side:
                    c, tw, a = side[kept[i]]
                    strata[(lang or "?", c, tw, 5 * i // (n - 1))].append((pid, c, a))
        sizes[pid] = full
    bad = [(w, words[w], c) for t in (GC_E, GC_I) for a, b, ca, cb in t
           for w, c in ((a, ca), (b, cb)) if words[w] != c]
    return pages, strata, sizes, (nlines, nmid, bad)

class Data:
    def __init__(self, dl, name):
        if name == "IT2a":
            pages, strata, nl, nm, bad = R.load(dl)
            full = {p: R.full_line_words(pages[p][2]) for p in pages}
            counts = (nl, nm, bad)
        else:
            pages, strata, full, counts = load_gc(dl)
        self.pages, self.strata, self.full, self.counts = pages, strata, full, counts
        self.cells, self.E, self.V, self.O = R.build_cells(strata)
        self.cellpages = [p for p in pages if (p, "e") in self.cells or (p, "i") in self.cells]
        self.sumv = {p: sum(self.V[(p, c)] for c in "ei" if (p, c) in self.cells) for p in self.cellpages}
        self.scored = sorted(p for p in self.cellpages
                             if self.sumv[p] >= 4 and len(full[p]) >= 4 and pages[p][0])
        self.size = {p: sum(full[p]) / len(full[p]) for p in full if full[p]}

    def scores(self, ids, O, classes=("e", "i")):
        out = {}
        for p in ids:
            cs = [(p, c) for c in classes if (p, c) in self.cells]
            if cs:
                out[p] = math.fsum(O[c] - float(self.E[c]) for c in cs) / \
                    math.sqrt(math.fsum(float(self.V[c]) for c in cs))
        return out

def centred(v):
    m = math.fsum(v) / len(v)
    r = [x - m for x in v]
    return r, math.sqrt(math.fsum(x * x for x in r))

def midranks(v):
    s = sorted(v)
    first, count = {}, Counter(s)
    for i, x in enumerate(s):
        first.setdefault(x, i)
    return [first[x] + (count[x] + 1) / 2 for x in v]

class Frame:
    """T1686's conventions: ids sorted, blocks by section, everything held as Fisher z."""
    def __init__(self, ids, pages, size, minimum=3, zform="scale"):
        self.zform = zform
        self.langs = []
        for lang in sorted({pages[p][0] for p in ids}):
            m = [p for p in ids if pages[p][0] == lang]
            if len(m) >= minimum:
                x, nx = centred(midranks([size[p] for p in m]))
                blocks = defaultdict(list)
                for i, p in enumerate(m):
                    blocks[pages[p][1] or "?"].append(i)
                self.langs.append((m, x, nx, [blocks[s] for s in sorted(blocks)], []))
        self.n = sum(len(l[0]) for l in self.langs)
        rng = random.Random(1686)
        for _ in range(R.PERMS):
            for m, x, nx, blocks, perms in self.langs:
                out = list(x)
                for block in blocks:
                    vals = [out[i] for i in block]
                    rng.shuffle(vals)
                    for i, v in zip(block, vals):
                        out[i] = v
                perms.append(out)

    def z(self, x, y, nx, ny):
        if self.zform == "scale":
            return math.atanh(math.sumprod(x, y) / (nx * ny))
        r = math.sumprod([a / nx for a in x], [b / ny for b in y])
        return math.atanh(max(-1 + 1e-16, min(1 - 1e-16, r)))

    def zs(self, xs, y, nx, ny):
        if self.zform != "scale":
            return [self.z(a, y, nx, ny) for a in xs]
        return list(map(math.atanh, map(truediv, map(math.sumprod, xs, repeat(y)), repeat(nx * ny))))

    def run(self, score, full=True):
        per = []
        for m, x, nx, _, perms in self.langs:
            y, ny = centred(midranks([score[p] for p in m]))
            per.append((len(m), self.zs((x, *perms), y, nx, ny)))
        pooled = [math.fsum(n * z[i] for n, z in per) / self.n for i in range(R.PERMS + 1)] \
            if len(per) > 1 else per[0][1]
        obs, null = pooled[0], pooled[1:]
        up = (1 + sum(v >= obs - 1e-9 for v in null)) / (R.PERMS + 1)
        lo = (1 + sum(v <= obs + 1e-9 for v in null)) / (R.PERMS + 1)
        wide = (1 + sum(abs(v) >= abs(obs) - 1e-9 for v in null)) / (R.PERMS + 1)
        out = {"rho": math.tanh(obs), "p": min(1.0, 2 * min(up, lo))}
        if not full:
            return out
        s = sorted(null)
        r = list(map(math.tanh, null))
        mr = math.fsum(r) / len(r)
        return {**out, "q": min(up, lo), "p_absolute": wide,
                "null_mean_rho": math.tanh(math.fsum(null) / len(null)), "null_mean_of_rho": mr,
                "sd": math.sqrt(math.fsum((v - mr) ** 2 for v in r) / len(r)),
                "lo": math.tanh(s[249]), "hi": math.tanh(s[9749]), "n": self.n}

def redeal(strata, shift, rng, odds="intercept"):
    O = Counter()
    for key in sorted(strata):
        toks = strata[key]
        N, K = len(toks), sum(t[2] for t in toks)
        if K == 0 or K == N:
            lab = [int(K == N)] * N
        else:
            s = [shift.get(p, 0.0) for p, _, _ in toks]
            if odds == "intercept":
                lo, hi = -40.0, 40.0
                for _ in range(60):
                    mid = (lo + hi) / 2
                    if sum(1 / (1 + math.exp(-mid - v)) for v in s) < K:
                        lo = mid
                    else:
                        hi = mid
                c = (lo + hi) / 2
            else:
                c = math.log(K / (N - K))
            pr = [1 / (1 + math.exp(-c - v)) for v in s]
            while True:
                lab = [rng.random() < q for q in pr]
                if sum(lab) == K:
                    break
        for (p, c_, _), a in zip(toks, lab):
            if a:
                O[(p, c_)] += 1
    return O

def shifts(d, over=None, ddof=0):
    ref = [d.size[p] for p in (over or d.scored)]
    m = sum(ref) / len(ref)
    sd = math.sqrt(sum((v - m) ** 2 for v in ref) / (len(ref) - ddof))
    return {p: .6 * (d.size[p] - m) / sd for p in d.scored}

def copies(d, frame, shift, seed, count, odds="intercept"):
    rng = random.Random(seed)
    return [frame.run(d.scores(d.scored, redeal(d.strata, shift, rng, odds)), full=False) for _ in range(count)]

def summary(got):
    rhos = sorted(g["rho"] for g in got)
    q = lambda f: rhos[math.ceil(len(rhos) * f / 100) - 1]
    return {"p01": sum(g["p"] < .01 for g in got), "p05": sum(g["p"] < .05 for g in got),
            "p_max": max(g["p"] for g in got), "rho_min": rhos[0], "rho_median": q(50), "rho_max": rhos[-1]}

def avg(v):
    v = list(v)
    return math.fsum(v) / len(v)

def main(dl, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    target = lambda n: json.loads((ROOT / "results/t1686" / n).read_text())
    checks, unstated, log = [], [], []
    def say(*a):
        log.append(" ".join(map(str, a)))
        print(log[-1], flush=True)
    def check(name, deciding, t, own, tol="exact", ok=None, where=""):
        if ok is None:
            ok = t == own if tol == "exact" else abs(t - own) <= tol
        checks.append((name, "yes" if deciding else "no", t, own, tol, "yes" if ok else "no", where))
    def near(name, deciding, t, own, tol, where=""):
        check(name, deciding, t, own if tol < 1e-6 else round(own, 6), tol if tol < 1e-6 else round(tol, 6),
              abs(t - own) <= tol, where)
    def ptol(q):
        return 4 * math.sqrt(2) * 2 * math.sqrt(q * (1 - q) / R.PERMS) + .0005
    def share(t, own, n):
        return round(R.pooled_tol(t, n, own, n) * n + .5, 2)

    it = Data(dl, "IT2a")
    gc = Data(dl, "GC2a")
    say("IT2a", it.counts, "GC2a", gc.counts)
    for name, d, lines, mid in (("IT2a", it, 3833, 25726), ("GC2a", gc, 3840, 27284)):
        check(f"{name} kept lines", False, lines, d.counts[0], where="results/t1639/pairs.md")
        check(f"{name} mid-line tokens", False, mid, d.counts[1], where="results/t1639/pairs.md")
        check(f"{name} twin words with a count mismatch", False, 0, len(d.counts[2]))
        sj = target(f"sizes_{name}.json")
        mine = {p: (len(d.full[p]), sum(d.full[p])) for p in d.pages if d.full[p]}
        theirs = {p: (v["full_lines"], v["words"]) for p, v in sj["sizes"].items()}
        check(f"{name} pages with full lines whose line or word count differs", False, 0,
              len(set(mine.items()) ^ set(theirs.items())), where=f"results/t1686/sizes_{name}.json")
        check(f"{name} scored pages that differ", False, 0, len(set(sj["scored_pages"]) ^ set(d.scored)),
              where=f"results/t1686/sizes_{name}.json")
        check(f"{name} summed V differing by over 1e-9", False, 0,
              sum(abs(float(d.sumv[p]) - v) > 1e-9 for p, v in sj["summed_V"].items()),
              where=f"results/t1686/sizes_{name}.json")
    check("IT2a cells", False, 177, len(it.cells), where="results/t1679/README.md")
    check("IT2a pages with a cell", False, 109, len(it.cellpages), where="results/t1686/README.md")
    low = sum(it.sumv[p] < 4 for p in it.cellpages)
    check("IT2a pages under summed V 4", False, 53, low)
    check("IT2a pages under 4 full lines", False, 1, len(it.cellpages) - low - len(it.scored))
    check("IT2a scored pages", False, 55, len(it.scored))
    check("IT2a scored pages in language A", False, 2, sum(it.pages[p][0] == "A" for p in it.scored))
    check("GC2a scored pages in language A", False, 4, sum(gc.pages[p][0] == "A" for p in gc.scored))

    frame = Frame(it.scored, it.pages, it.size)
    score = it.scores(it.scored, it.O)
    main_ = frame.run(score)
    sj = target("score_IT2a.json")
    where = "results/t1686/score_IT2a.json"
    check("pages in pooled rho", True, 53, main_["n"], where=where)
    near("pooled rho", True, .239, main_["rho"], .0005, "results/t1686/README.md")
    near("null mean rho", True, .282, main_["null_mean_rho"],
         4 * math.sqrt(2) * main_["sd"] / 100 + .0005, "results/t1686/README.md")
    near("two-sided p", True, .614, main_["p"], ptol(main_["q"]), "results/t1686/README.md")
    for key, t in (("rho", "rho"), ("p", "p"), ("p_absolute", "p_absolute"), ("null_mean_rho", "null_mean_rho"),
                   ("lo", "null_rho_2.5"), ("hi", "null_rho_97.5")):
        near(f"pooled {t} to 1e-9", False, sj["pooled"][t], main_[key], 1e-9, where)
    other = json.loads((ROOT / "results/t1663/score_IT2a.json").read_text())["cells"]
    tv = {(c["page"], c["pair"]): c["V"]
          for c in json.loads((ROOT / "results/t1663/cells_IT2a.json").read_text())["cells"]}
    top, bot = defaultdict(list), defaultdict(list)
    for c in other:
        v = tv[c["page"], c["pair"]]
        top[c["page"]].append(c["z"] * math.sqrt(v))
        bot[c["page"]].append(v)
    glyph = {p: math.fsum(top[p]) / math.sqrt(math.fsum(bot[p]))
             for p in it.scored if p in top and math.fsum(bot[p]) >= 4}
    extra = {"e": it.scores(it.scored, it.O, ("e",)), "i": it.scores(it.scored, it.O, ("i",)), "t1663": glyph}
    printed = {"e": (53, .230, .198, .056, .341, .650), "i": (52, .138, .240, .070, .402, .252),
               "t1663": (53, .475, .509, .385, .634, .651)}
    for key, sc in extra.items():
        r = Frame(sorted(sc), it.pages, it.size).run(sc)
        n, rho, nm, lo, hi, p = printed[key]
        dec = key != "t1663"
        check(f"{key} pages", False, n, r["n"], where="results/t1686/README.md")
        near(f"{key} rho", False, rho, r["rho"], .0005)
        near(f"{key} null mean rho", False, nm, r["null_mean_rho"], 4 * math.sqrt(2) * r["sd"] / 100 + .0005)
        near(f"{key} null 2.5%", False, lo, r["lo"], .0005)
        near(f"{key} null 97.5%", False, hi, r["hi"], .0005)
        near(f"{key} two-sided p", dec, p, r["p"], ptol(r["q"]), "results/t1686/README.md")
        say(key, r)
    for sec, label, w, s in (("B", "bath", 8.6, -1.3), ("S", "recipe", 10.9, 1.5)):
        ids = [p for p in it.scored if it.pages[p][0] == "B" and it.pages[p][1] == sec]
        near(f"{label} mean words per full line", False, w, avg(it.size[p] for p in ids), .05)
        near(f"{label} mean run score", False, s, avg(score[p] for p in ids), .05)

    link = shifts(it)
    res = {}
    for key, seed, n, sh in (("forecast", 16861, 1000, link), ("control", 16862, 20, link),
                             ("null arm", 16863, 20, {})):
        res[key] = summary(copies(it, frame, sh, seed, n))
        say("IT2a", key, res[key])
    f, c, z = res["forecast"], res["control"], res["null arm"]
    fj = target("forecast_IT2a.json")
    check("forecast copies p<.01", True, 1000, f["p01"], share(1000, f["p01"], 1000),
          abs(1000 - f["p01"]) <= share(1000, f["p01"], 1000), "results/t1686/forecast_IT2a.json")
    check("forecast gate", True, "pass", "pass" if f["p01"] >= 970 else "fail")
    check("control copies p<.01", True, 20, c["p01"], share(20, c["p01"], 20),
          abs(20 - c["p01"]) <= share(20, c["p01"], 20), "results/t1686/control_IT2a.json")
    check("control gate", True, "pass", "pass" if c["p01"] >= 18 else "fail")
    check("null arm copies p<.01", True, 0, z["p01"], share(0, z["p01"], 20),
          z["p01"] <= share(0, z["p01"], 20), "results/t1686/null_arm_IT2a.json")
    check("null arm copies p<.05", False, 0, z["p05"])
    for key in ("p_max", "rho_min", "rho_median", "rho_max"):
        near(f"forecast {key} to 1e-9", False, fj[key], f[key], 1e-9, "results/t1686/forecast_IT2a.json")
    near("forecast largest p", False, .0076, f["p_max"], .00005)
    near("control largest p", False, .0002, c["p_max"], .00005)
    near("median planted rho", False, .80, f["rho_median"], .005)
    for key, file in (("control", "control_IT2a.json"), ("null arm", "null_arm_IT2a.json")):
        n, seed, sh = (20, 16862, link) if key == "control" else (20, 16863, {})
        mine = [(g["rho"], g["p"]) for g in copies(it, frame, sh, seed, n)]
        check(f"{key} draws differing by over 1e-9", False, 0,
              sum(abs(a - d["rho"]) > 1e-9 or abs(b - d["p"]) > 1e-9
                  for (a, b), d in zip(mine, target(file)["draws"])), where="results/t1686/" + file)

    gframe = Frame(gc.scored, gc.pages, gc.size)
    glink = shifts(gc)
    g = summary(copies(gc, gframe, glink, 16861, 1000))
    say("GC2a forecast", g)
    pt, po = .264, g["p01"] / 1000
    tol = 4 * math.sqrt(pt * (1 - pt) / 1000 + po * (1 - po) / 1000) * 1000 + .5
    check("GC2a forecast copies p<.01", True, 264, g["p01"], round(tol, 2), abs(264 - g["p01"]) <= tol,
          "results/t1686/forecast_GC2a.json")
    check("GC2a forecast gate", True, "fail", "pass" if g["p01"] >= 970 else "fail")
    gj = target("forecast_GC2a.json")
    for key in ("p_max", "rho_min", "rho_median", "rho_max"):
        near(f"GC2a forecast {key} to 1e-9", False, gj[key], g[key], 1e-9, "results/t1686/forecast_GC2a.json")
    a = [l for l in gframe.langs if len(l[0]) == 4][0]
    near("GC2a share of permutations keeping the 4 A pages in order", False, .16,
         sum(x == a[1] for x in a[4]) / R.PERMS, .005, "results/t1686/gc2a_forecast_why.json")
    call = "control-failed" if f["p01"] < 970 or c["p01"] < 18 else \
        "supported" if main_["p"] < .01 else "refuted" if main_["p"] > .05 else "mixed"
    check("call", True, "refuted", call)

    # no language minimum, and other unstated steps
    def row(step, taken, alternative, number, under_taken, under_alt):
        unstated.append((step, taken, alternative, number, under_taken, under_alt))
        say("unstated", unstated[-1])
    nomin = summary(copies(gc, Frame(gc.scored, gc.pages, gc.size, minimum=1), glink, 16861, 1000))
    row("GC2a forecast with no language page minimum (asked by the issue)", "minimum 3", "no minimum",
        "GC2a forecast copies p<.01 of 1000", g["p01"], nomin["p01"])
    f1 = Frame(it.scored, it.pages, it.size, minimum=1, zform="clamp")
    r1 = f1.run(score)
    f1s = summary(copies(it, f1, link, 16861, 1000))
    for num, x, y in (("pooled rho", main_["rho"], r1["rho"]), ("two-sided p", main_["p"], r1["p"]),
                      ("forecast copies p<.01 of 1000", f["p01"], f1s["p01"])):
        row("language page minimum (not in the task rule)", "minimum 3", "no minimum, |rho| clamped under 1",
            "IT2a " + num, round(x, 4), round(y, 4))
    bonly = [p for p in gc.scored if gc.pages[p][0] == "B"]
    bf = Frame(bonly, gc.pages, gc.size)
    class Sub: pass
    s = Sub(); s.__dict__.update(gc.__dict__); s.scored = bonly; s.scores = gc.scores
    gb = summary(copies(s, bf, shifts(s), 16861, 1000))
    row("language A in GC2a (recount's addition, forecast only)", "A kept", "B pages only",
        "GC2a forecast copies p<.01 of 1000", g["p01"], gb["p01"])
    cl = summary(copies(gc, Frame(gc.scored, gc.pages, gc.size, zform="clamp"), glink, 16861, 1000))
    row("Fisher z when |rho| is 1", "atanh of dot/(nx ny) in floating point", "rho clamped to 1-1e-16",
        "GC2a forecast copies p<.01 of 1000", g["p01"], cl["p01"])
    row("null mean", "tanh of the mean z", "mean of rho", "IT2a null mean", round(main_["null_mean_rho"], 4),
        round(main_["null_mean_of_rho"], 4))
    row("two-sided p (T1686 plan's choice)", "twice the smaller tail", "share at or beyond |rho|",
        "IT2a p", round(main_["p"], 4), round(main_["p_absolute"], 4))
    blind = R.Test([p for p in it.pages if p in set(it.scored)], it.pages, it.size).run(score)
    row("page order fed to the shuffles", "page ids sorted", "file order", "IT2a p",
        round(main_["p"], 4), round(blind[2], 4))
    alt = summary(copies(it, frame, link, 16861, 1000, odds="margin"))
    row("base odds of the rejection draw", "intercept giving K expected", "K/(N-K)", "IT2a forecast largest p",
        round(f["p_max"], 4), round(alt["p_max"], 4))
    for label, sh in (("sample sd", shifts(it, ddof=1)),
                      ("B pages only", shifts(it, over=[p for p in it.scored if it.pages[p][0] == "B"]))):
        alt = summary(copies(it, frame, sh, 16861, 1000))
        row("standardizing words per line", "population sd over all 55 scored pages", label,
            "IT2a forecast largest p", round(f["p_max"], 4), round(alt["p_max"], 4))

    for name, header, rows in (
            ("checks.csv", ("number", "deciding", "target", "own", "tolerance", "match", "target_file"), checks),
            ("unstated.csv", ("step", "convention_taken", "alternative", "number", "taken", "alternative_value"),
             unstated)):
        with open(out / name, "w", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(header)
            w.writerows(rows)
    say("checks", len(checks), "deciding", sum(r[1] == "yes" for r in checks), "failed",
        [r for r in checks if r[5] == "no"])
    (out / "compare_log.txt").write_text("\n".join(log) + "\n")

if __name__ == "__main__":
    main(*sys.argv[1:])
