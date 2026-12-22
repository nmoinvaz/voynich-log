"""T532: tables with k spellings per letter and role, chosen by the nearest-word habit. Plan: results/t532/plan.md.
Usage: PYTHONHASHSEED=0 t532_multi_spelling.py REPO BIBLES WORK DL OUTDIR"""
import collections, json, math, multiprocessing, os, random, statistics, sys, types
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t521_nearest_spelling as P  # noqa: E402
if len(sys.argv) == 6: sys.argv.append(sys.argv[5])  # t518 reads a sixth argument only its own controls use
import t518_slot_target as T8  # noqa: E402

R, D9 = P.R, P.D9
F, U, N, T448, SC = R.F, R.U, R.N, R.T448, R.SC
TABLE_SEED, SEEDS, H_GRID, KS = 532, range(480, 483), (0, .25, .5), (1, 2, 3)
CELLS = [(1, 0)] + [(k, h) for k in (2, 3) for h in H_GRID]
ROLES = ("unigram", "prefix", "suffix")
BASE, ALL, SPELL, VOY = {}, {}, {}, {}
STATE = {"k": None}


# ---- code budget and draw
def grammar(strings):
    c = collections.defaultdict(collections.Counter)
    for s in strings:
        p = ("^", *N.glyphs(s), "$")
        for a, b in zip(p, p[1:]): c[a][b] += 1
    return c


def tails(g, n):
    """w[m][a]: weight and number of the ways to write m more glyphs after a and then stop."""
    w = [{a: (g[a]["$"], int(g[a]["$"] > 0)) for a in g}]
    for _ in range(n):
        last = w[-1]
        w.append({a: (sum(c * last[b][0] for b, c in g[a].items() if b != "$"),
                      sum(last[b][1] for b in g[a] if b != "$")) for a in g})
    return w


def count(g, n): return tails(g, n)[n]["^"][1]


def every(g, n, w, a="^", weight=1):
    if not n: yield "", weight * g[a]["$"]; return
    for b, c in g[a].items():
        if b != "$" and w[n - 1][b][1]:
            for s, v in every(g, n - 1, w, b, weight * c): yield b + s, v


def sample(g, n, used, rnd):
    """An unused string of n glyphs, in proportion to the product of pair counts; None if there is none."""
    w = tails(g, n)
    if not w[n]["^"][1]: return None
    if w[n]["^"][1] <= 20000:
        free = [(s, v) for s, v in every(g, n, w) if s not in used]
        return rnd.choices([s for s, _ in free], [v for _, v in free])[0] if free else None
    while True:
        a, s = "^", ""
        for m in range(n, 0, -1):
            nxt = [b for b in g[a] if b != "$" and w[m - 1][b][0]]
            a = rnd.choices(nxt, [g[a][b] * w[m - 1][b][0] for b in nxt])[0]; s += a
        if s not in used: return s


def of(role, t=None): return [s for c, s in BASE.items() if c.split("_")[0] == role and (t is None or c.split("_")[1] == t)]


def draw():
    """code -> [archive spelling, second, third], and how each new one was found."""
    rnd = random.Random(TABLE_SEED); used = set(BASE.values())
    tg = {(r, t): grammar(of(r, t)) for r in ROLES for t in N.TABLES}; rg = {r: grammar(of(r)) for r in ROLES}
    ag = grammar(BASE.values())
    top = {r: max(len(N.glyphs(s)) for s in of(r)) for r in ROLES}
    out = {c: [s] for c, s in BASE.items()}
    how = {j: collections.Counter() for j in (2, 3)}
    for j in (2, 3):
        for c in rnd.sample(list(BASE), len(BASE)):
            role, t, _ = c.split("_"); n0 = len(N.glyphs(BASE[c]))
            lengths = sorted(range(1, top[role] + 1), key=lambda n: (abs(n - n0), n < n0))
            s, n, source = next(((s, n, source) for n in lengths for source, g in (("table grammar", tg[role, t]), ("role grammar", rg[role]), ("archive grammar", ag))
                                 if (s := sample(g, n, used, rnd))), (None, None, None))
            if not s: how[j]["no string"] += 1; continue
            assert len(N.glyphs(s)) == n and s not in used
            used.add(s); out[c].append(s)
            how[j][source] += 1; how[j]["same length"] += n == n0; how[j]["longer"] += n > n0; how[j]["shorter"] += n < n0
    return out, how


def budget():
    glyphs = {g for s in BASE.values() for g in N.glyphs(s)}
    taken = collections.Counter(len(N.glyphs(s)) for s in set(BASE.values()))
    rows = []
    for role in ROLES:
        rg = grammar(of(role))
        for n in sorted({len(N.glyphs(s)) for s in of(role)}):
            per = [count(grammar(of(role, t)), n) for t in N.TABLES]
            rows.append({"role": role, "length": n, "codes": sum(len(N.glyphs(s)) == n for s in of(role)),
                         "all": len(glyphs) ** n, "role grammar": count(rg, n), "table grammar": [min(per), max(per)]})
    total = collections.Counter(len(N.glyphs(s)) for s in BASE.values())
    return {"glyphs": len(glyphs), "rows": rows,
            "by length": {n: {"codes": total[n], "distinct strings used": taken[n], "all": len(glyphs) ** n} for n in sorted(total)}}


# ---- the scribe and the reader with k spellings
def install(k):
    if STATE["k"] == k: return
    STATE["k"] = k
    SPELL.clear(); SPELL.update({c: v[:k] for c, v in ALL.items()})
    rows = [(c, v[i]) for i in range(k) for c, v in SPELL.items()]
    frame = types.SimpleNamespace(iterrows=lambda: ((i, {"code": c, "glyphs": g}) for i, (c, g) in enumerate(rows)))
    N.MAPS = N.decoder.build_reverse_mappings(frame)
    N.cipher.unigram_glyphs = {g for c, g in rows if c.startswith("unigram_")}
    catalog = collections.defaultdict(set)
    pre, suf = [[(c, g) for c, g in rows if c.startswith(r)] for r in ("prefix_", "suffix_")]
    for p, a in pre:
        for s, b in suf: catalog[a + b].add((p, s))
    N.cipher.bigram_catalog = catalog
    F.UNI, F.PRE, F.SUF = {}, {}, {}
    for c, g in rows:
        role, t, a = c.split("_"); {"unigram": F.UNI, "prefix": F.PRE, "suffix": F.SUF}[role].setdefault(g, []).append((t, a))
    for cache in (F.READ, R.READ, R.CANDS, U.PARSE, U.UNDO, LEGAL): cache.clear()


LEGAL = {}


def legal(p, s):
    if (p, s) not in LEGAL:
        LEGAL[p, s] = [a + b for a in SPELL[p] for b in SPELL[s] if a + b not in N.cipher.unigram_glyphs
                       and not any(x != (p, s) for x in N.cipher.bigram_catalog.get(a + b, ()))]
    return LEGAL[p, s]


def choose(sc, opts):
    if len(opts) == 1: return opts[0]
    if P.HABIT["h"] and getattr(sc, "hist", None) and sc.coin.random() < P.HABIT["h"]:
        return min(opts, key=lambda w: min((P.distance(N.glyphs(w), x), age) for age, x in enumerate(reversed(sc.hist))))
    if not hasattr(sc, "pick"): sc.pick = random.Random(f"pick {P.HABIT['seed']}")
    return sc.pick.choice(opts)


def word(self, unit, last):
    """t461's Scribe.word, then a choice among the spellings in the cell."""
    rule = None
    if last is not None and self.q and self.rnd.random() < self.q:
        rule = self.table(N.cls(last), "unigram" if len(unit) == 1 else "prefix", unit[0])
    if len(unit) == 1: return choose(self, SPELL[f"unigram_{rule or self.card()}_{unit}"])
    for i in range(N.cipher.MAX_BIGRAM_RETRIES):
        if i == 20: rule = None
        p = f"prefix_{rule or self.card()}_{unit[0]}"; s = f"suffix_{self.card()}_{unit[1]}"
        if opts := legal(p, s): return choose(self, opts)
    raise RuntimeError(f"no unambiguous spelling for {unit}")


def read_with_k(plain):
    """The reader knows each spelling of a cell is taken 1 time in k."""
    return lambda g, c, q: [(a, v - len(a) * math.log(STATE["k"])) for a, v in plain(g, c, q)]


def setup():
    R.setup()
    BASE.update(N.G)
    N.Scribe.__mro__[1].word = word
    F.place = P.place
    R.readings = read_with_k(R.readings)


# ---- jobs
def text(k, L, h, seed):
    install(k); return P.text(L, h, seed)


def reader(job):
    k, h, L, seed = job
    T, truth = text(k, L, h, seed)
    return job, P.recover(T, truth, L)


def slot(ws, L):
    r = T8.score(ws[:len(VOY[L]["words"])])
    return {x: r[x] for x in ("tok_R", "typ_R", "readable", "N")}


def score(job):
    k, h, L, seed = job
    T = text(k, L, h, seed)[0]
    m = R.measure(T)
    return job, {**m, "gates": D9.gate_measures(N.flat(T)), "slot": slot(SC.words(T), L), "glyphs": SC.mean_len(SC.words(T)), "misses": T448.misses(m["t448"], VOY[L]["t448"])}


def key(job): return "|".join(map(str, job))


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    setup()
    OUT = U.OUT; OUT.mkdir(parents=True, exist_ok=True); RES = OUT.parent
    drawn, how = draw(); ALL.update(drawn)
    res = {"budget": budget(), "draw": how}
    (OUT / "tables.csv").write_text("code,first,second,third\n" + "".join(f"{c},{','.join(v)}\n" for c, v in ALL.items()))
    md = ["## T532 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used."]

    def say(*lines):
        md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)

    def dump():
        (OUT / "t532.json").write_text(json.dumps(res, indent=1) + "\n")

    def stop(verdict):
        res["verdict"] = verdict; dump(); print("verdict:", verdict); sys.exit()

    say("", "### 0. Draw", "", *(f"Spelling {j}: {dict(c)}" for j, c in how.items()))
    full = [k for k in KS if all(len(v) >= k for v in ALL.values())]
    res["k filled"] = full
    cells = [c for c in CELLS if c[0] in full]

    install(1)
    same = {"B": sum(F.dump(text(1, "B", 0, i)[0]) == (RES / f"t509/{D9.NAME}_seed{i}.lines.jsonl").read_text() for i in range(480, 485)),
            "A": sum(F.dump(text(1, "A", 0, i)[0]) == (RES / f"t489/r2_q050_m025_f006_A_seed{i}.lines.jsonl").read_text() for i in range(1, 6))}
    res["reproduced"] = same
    say("", "### 1. k 1, h 0", "", f"B against T509 seeds 480-484: {same['B']}/5 byte-identical.", f"A against T489 seeds 1-5: {same['A']}/5 byte-identical.")
    if same != {"A": 5, "B": 5}: stop("control-failed")

    planted = {i: SC.near(P.plant(text(1, "B", 0, i)[0], random.Random(f"plant {i}")), random.Random(1)) for i in range(480, 485)}
    res["planted"] = planted
    say("", "### 2. Planted near-repeats (rate .2), B", "", "| Seed | Near-repeat excess |", "|---:|---:|", *(f"| {i} | {v:+.1%} |" for i, v in planted.items()))
    if not all(v > 0 for v in planted.values()): stop("control-failed")

    for L in "AB": VOY[L] = {"words": SC.words(U.V[L])}
    v = {L: slot(VOY[L]["words"], L) for L in "AB"}
    t509 = [slot(SC.words(text(1, "B", 0, i)[0]), "B") for i in range(480, 485)]
    got = [round(v["A"]["tok_R"], 1), round(v["A"]["typ_R"], 1), round(v["B"]["tok_R"], 1), round(v["B"]["typ_R"], 1),
           round(statistics.median(r["tok_R"] for r in t509), 1), round(statistics.median(r["typ_R"] for r in t509), 1)]
    ok = got == [80.8, 50.4, 85.0, 49.6, 87.2, 52.7]
    say("", "### 3. T518 slot shares", "", f"Voynich A, Voynich B, T509 B (tokens, types): {got}; T518's: {ok}")
    if not ok: stop("control-failed")

    for L in "AB":
        m = R.measure(U.V[L])
        VOY[L].update({**m, "gates": D9.gate_measures(N.flat(U.V[L])), "slot": v[L], "glyphs": SC.mean_len(VOY[L]["words"])})
    res["voynich"] = {L: {k: x for k, x in VOY[L].items() if k != "words"} for L in "AB"}
    pool = multiprocessing.get_context("fork").Pool(2)

    def jobs(fn, js, tag):
        out = {}
        for j, x in pool.imap_unordered(fn, js, 1):
            out[j] = x
            print(tag, j, round(x, 4) if tag == "reader" else (round(x["near"], 3), round(x["gates"]["edge"], 3), x["misses"]), file=sys.stderr, flush=True)
            res.setdefault(tag, {})[key(j)] = x; dump()
        return out

    rec = jobs(reader, [(k, h, L, i) for k, h in cells for L in "BA" for i in SEEDS], "reader")
    low = {(k, h, L): min(rec[k, h, L, i] for i in SEEDS) for k, h in cells for L in "BA"}
    say("", "### 4. Reader, lowest of seeds 480-482 (bar 99%)", "", "| k | h | B | A |", "|---:|---:|---:|---:|",
        *(f"| {k} | {h} | {low[k, h, 'B']:.2%} | {low[k, h, 'A']:.2%} |" for k, h in cells))
    passed = [c for c, x in low.items() if x >= .99]
    res["passed"] = [key(c) for c in passed]
    if not any(c[0] > 1 for c in passed): stop("control-failed")
    jobs(score, [(*c, i) for c in passed for i in SEEDS], "runs")

    med = lambda c, f: statistics.median(f(res["runs"][key((*c, i))]) for i in SEEDS)
    both = [c for c in cells if c[0] > 1 and (*c, "B") in passed and (*c, "A") in passed]
    if both:
        best = min(both, key=lambda c: (med((*c, "B"), lambda x: len(x["misses"])), abs(med((*c, "B"), lambda x: x["near"]) - VOY["B"]["near"]), c))
        res["best"] = key(best)
        for L in "BA":
            for i in SEEDS:
                T = text(best[0], L, best[1], i)[0]
                (OUT / f"{L}_seed{i}.lines.jsonl").write_text(F.dump(T))
                layout = [[[len(ln) for ln in para] for para in page] for page in T]
                (OUT / f"{L}_seed{i}.layout.json").write_text(json.dumps(layout, separators=(",", ":")) + "\n")
    res["leads"] = [key((k, h)) for k, h in cells if k > 1 and (k, h, "B") in passed and med((k, h, "B"), lambda x: len(x["misses"])) <= 3]
    dump(); print("best", res.get("best"), "leads", res["leads"])
