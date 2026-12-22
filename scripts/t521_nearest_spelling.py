"""T521: with chance h the scribe takes the homophone nearest the words he just wrote. Plan: results/t521/plan.md.
Usage: PYTHONHASHSEED=0 t521_nearest_spelling.py REPO BIBLES WORK DL OUTDIR"""
import collections, functools, json, multiprocessing, os, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t509_deck_fresh as D9  # noqa: E402

R = D9.R
F, U, N, T448, SC = R.F, R.U, R.N, R.T448, R.SC
W, FRAC, DECK = 5, .06, {"A": 0, "B": 2}
H_GRID, FIT, SEEDS = (.1, .25, .5, .75, 1.0), range(480, 483), range(530, 535)
HABIT = {"h": 0, "seed": None}
CANDS = {}


@functools.lru_cache(maxsize=1 << 20)
def distance(a, b):
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        prev, row[0] = row[0], i
        for j, y in enumerate(b, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (x != y))
    return row[-1]


def candidates(unit):
    """Allowed spellings of a letter or pair, the more heavily carded tables first."""
    w = N.cipher.CARD_WEIGHTS[False]
    key = unit, tuple(w.values())
    if key not in CANDS:
        if len(unit) == 1:
            out = [(w[t], N.G[f"unigram_{t}_{unit}"]) for t in N.TABLES]
        else:
            out = []
            for t in N.TABLES:
                for t2 in N.TABLES:
                    p, s = f"prefix_{t}_{unit[0]}", f"suffix_{t2}_{unit[1]}"
                    g = N.G[p] + N.G[s]
                    if g not in N.cipher.unigram_glyphs and not any(x != (p, s) for x in N.cipher.bigram_catalog.get(g, ())):
                        out.append((w[t] * w[t2], g))
        CANDS[key] = [(s, N.glyphs(s)) for _, s in sorted(out, key=lambda x: -x[0])]
    return CANDS[key]


def nearest(unit, hist):
    """The spelling fewest glyph changes from a recent word, the latest word first on ties."""
    return min(candidates(unit), key=lambda c: min((distance(c[1], h), age) for age, h in enumerate(reversed(hist))))[0]


def hook():
    base = N.Scribe.__mro__[1]
    plain = base.word

    def word(self, unit, last):
        if HABIT["h"] and getattr(self, "hist", None):
            if self.coin.random() < HABIT["h"]: return nearest(unit, self.hist)
        return plain(self, unit, last)

    base.word = word


def place(units, q, seed, f):
    """F.place, with the scribe keeping the last W words of the page in view."""
    s = N.stream(units, "tab", q); scale = SC.mean_len(s[:20000]) / F.VM_[0] / (1 - f)
    sc, join = N.Scribe("tab", q, seed), random.Random(f"fuse {seed}")
    sc.coin = random.Random(f"near {seed}")
    T, truth, i, last = [], [], 0, None
    for sk in F.SK_[0]:
        pg = []
        sc.hist = collections.deque(maxlen=W)
        for n, w in sk:
            lines, cur, cl, count = [], [], 0, 0
            while True:
                fuse = bool(f and cur and join.random() < f)
                if count == n and not fuse: break
                if i == len(units): raise RuntimeError("plaintext used up")
                u = units[i]; i += 1
                if not cur: last = None
                x = N.glyphs(sc.word(u, last))
                if fuse:
                    cur[-1] += x; truth[-1] += u
                else:
                    if cur and cl + len(x) > w * scale:
                        lines.append(cur); cur, cl = [], 0
                        x = N.glyphs(sc.word(u, None))
                    cur.append(x); truth.append(u); count += 1
                sc.hist.append(x)
                cl += len(x); last = x[-1]
            lines.append(cur); pg.append(lines)
        T.append(pg)
    return T, truth


def text(L, h, seed):
    HABIT.update(h=h, seed=seed)
    return R.text(L, DECK[L], FRAC, seed)


def recover(T, truth, L):
    return F.share_right([x for ln in N.flat(T) for x in R.read_line(ln, FRAC, F.Q[L])], truth)


def run(job):
    L, h, seed = job
    T, truth = text(L, h, seed)
    m = R.measure(T)
    return job, {**m, "recovered": recover(T, truth, L), "gates": D9.gate_measures(N.flat(T)),
                 "misses": T448.misses(m["t448"], TV[L]["t448"])}


def plant(T, rnd, rate=.2):
    """Positive control: some words become the word before them with one glyph changed."""
    glyphs = sorted({g for ln in N.flat(T) for w in ln for g in w})
    for ln in N.flat(T):
        for i in range(1, len(ln)):
            if rnd.random() < rate:
                w = list(ln[i - 1]); k = rnd.randrange(len(w)); w[k] = rnd.choice([g for g in glyphs if g != w[k]]); ln[i] = tuple(w)
    return T


def setup():
    R.setup()
    hook()
    F.place = place


TV = {}

if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    setup()
    OUT = U.OUT; OUT.mkdir(parents=True, exist_ok=True); RES = OUT.parent
    for L in "AB": TV[L] = {**R.measure(U.V[L]), "gates": D9.gate_measures(N.flat(U.V[L]))}
    res = {"voynich": TV}
    md = ["## T521 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used."]

    def say(*lines):
        md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)

    def dump():
        (OUT / "t521.json").write_text(json.dumps(res, indent=1) + "\n")

    def stop(verdict):
        res["verdict"] = verdict; dump(); print("verdict:", verdict); sys.exit()

    # control 1: h = 0
    same = {"B": sum(F.dump(text("B", 0, i)[0]) == (RES / f"t509/{D9.NAME}_seed{i}.lines.jsonl").read_text() for i in range(480, 485)),
            "A": sum(F.dump(text("A", 0, i)[0]) == (RES / f"t489/r2_q050_m025_f006_A_seed{i}.lines.jsonl").read_text() for i in range(1, 6))}
    res["reproduced"] = same
    say("", "### 1. h = 0", "", f"B against T509 seeds 480-484: {same['B']}/5 byte-identical.", f"A against T489 f .06 seeds 1-5: {same['A']}/5 byte-identical.")
    if same != {"A": 5, "B": 5}: stop("control-failed")

    # control 2: planted near-repeats
    planted = {i: SC.near(plant(text("B", 0, i)[0], random.Random(f"plant {i}")), random.Random(1)) for i in range(480, 485)}
    res["planted"] = planted
    ok = all(v > 0 for v in planted.values())
    say("", "### 2. Planted near-repeats (rate .2), B", "", "| Seed | Near-repeat excess |", "|---:|---:|",
        *(f"| {i} | {v:+.1%} |" for i, v in planted.items()), "", f"All above 0: {ok}")
    if not ok: stop("control-failed")

    pool = multiprocessing.get_context("fork").Pool(2)

    def jobs(js, tag):
        out = {}
        for j, x in pool.imap_unordered(run, js, 1):
            out[j] = x
            print(tag, j, round(x["recovered"], 4), round(x["near"], 3), x["misses"], file=sys.stderr, flush=True)
            res.setdefault(tag, {})["|".join(map(str, j))] = x; dump()
        return out

    fit = jobs([("B", h, i) for h in (0, *H_GRID) for i in FIT], "fit")
    med = lambda h, k: statistics.median(fit["B", h, i][k] for i in FIT)
    elig = [h for h in H_GRID if all(fit["B", h, i]["recovered"] >= .99 for i in FIT)]
    best = min(elig, key=lambda h: (abs(med(h, "near") - TV["B"]["near"]), h)) if elig else H_GRID[0]
    res.update(eligible=elig, chosen=best)
    say("", "### Fit on B, seeds 480-482", "", "| h | Near-repeat excess, median | Reader, lowest | T448 missed, median |", "|---:|---:|---:|---:|",
        *(f"| {h} | {med(h, 'near'):+.1%} | {min(fit['B', h, i]['recovered'] for i in FIT):.2%} | "
          f"{statistics.median(len(fit['B', h, i]['misses']) for i in FIT)} |" for h in (0, *H_GRID)),
        "", f"Eligible h: {elig or 'none'}. Chosen: {best}.")

    # verdict seeds; h = 0 on the same seeds as a baseline
    ver = jobs([(L, h, i) for h in (best, 0) for L in "BA" for i in SEEDS], "verdict_runs")
    for L in "BA":
        for i in SEEDS:
            T = text(L, best, i)[0]
            name = f"r2_q{round(F.Q[L] * 100):03d}_m025_fixed_s{DECK[L] * 100:03d}_f006_near{round(best * 100):03d}_{L}_seed{i}"
            (OUT / f"{name}.lines.jsonl").write_text(F.dump(T))
            layout = [[[len(ln) for ln in para] for para in page] for page in T]
            (OUT / f"{name}.layout.json").write_text(json.dumps(layout, separators=(",", ":")) + "\n")
    low = [j for j, x in ver.items() if j[1] == best and x["recovered"] < .99]
    say("", f"### 3. Reader on the verdict seeds, h = {best}", "", "| Layout | Seed | Recovered |", "|---|---:|---:|",
        *(f"| {L} | {i} | {ver[L, best, i]['recovered']:.2%} |" for L in "BA" for i in SEEDS), "", f"All at 99% or more: {not low}")

    mid = lambda L, k: statistics.median(ver[L, best, i][k] for i in SEEDS)
    near_ok = {L: abs(mid(L, "near") - TV[L]["near"]) <= .25 * TV[L]["near"] for L in "AB"}
    misses = statistics.median(len(ver["B", best, i]["misses"]) for i in SEEDS)
    above = [h for h in elig if med(h, "near") > 0]
    res["checks"] = {"near within 25%": near_ok, "B misses": misses, "h with near above 0": above}
    if low and elig: stop("control-failed")
    stop("favored" if all(near_ok.values()) and misses <= 3 else "refuted" if not above else "undecided")
