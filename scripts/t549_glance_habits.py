"""T549: T535's scribe scored on four line-above traits, then given two glance habits. Plan: results/t549/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t549_glance_habits.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import collections, json, multiprocessing, os, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t535_combined_edge as S  # noqa: E402
import t327_oddity_screen2 as Q  # noqa: E402
import t358_vertical_echo as E  # noqa: E402
from t328_gap_junction import lines as voy_lines  # noqa: E402
from t348_vertical_avoid import cover, offsets  # noqa: E402
from anomaly_map import headers  # noqa: E402
from t130_133 import zl_lines  # noqa: E402

C, K, M, N, U, R, SC, S22, SLOT, T448 = S.C, S.K, S.M, S.N, S.U, S.R, S.SC, S.S22, S.SLOT, S.T448
F, P, H = C.F, C.P, C.H
LOOK = {"a": 0, "v": 0}
COUNT = collections.Counter()
A_GRID, V_GRID = (.10, .25, .40), (.05, .10, .20)
FIT, SEEDS, OLD = range(480, 483), range(700, 705), range(610, 615)
LOGGED = {"A": {"echo": 1.07, "peak": .031, "open": .48, "mi_z": 15.3, "word": .94},
          "B": {"echo": 1.11, "peak": .059, "open": .77, "mi_z": 11.6, "word": .89}}
PEAK, OPEN_TOL, WORD_TOL, MISS = (.028, .088), .10, .15, {"A": 3, "B": 2}


def options(unit, rule):
    """(card weight, spelling, glyphs) the scribe may take; the charted table stays when the chart named one."""
    key = "t549", unit, rule
    if key not in P.CANDS:
        w = N.cipher.CARD_WEIGHTS[False]
        first = [rule] if rule else list(N.TABLES)
        out = []
        for t in first:
            if len(unit) == 1: out.append((w[t], N.G[f"unigram_{t}_{unit}"])); continue
            for t2 in N.TABLES:
                p, s = f"prefix_{t}_{unit[0]}", f"suffix_{t2}_{unit[1]}"
                g = N.G[p] + N.G[s]
                if g not in N.cipher.unigram_glyphs and not any(x != (p, s) for x in N.cipher.bigram_catalog.get(g, ())):
                    out.append((w[t2] if rule else w[t] * w[t2], g))
        P.CANDS[key] = [(k, g, N.glyphs(g)) for k, g in out if k > 0]
    return P.CANDS[key]


def hook_look():
    base = N.Scribe.__mro__[1]
    base.above = base.ruled = None
    inner, table = base.word, base.table

    def table_seen(self, c, state, letter):
        self.ruled = table(self, c, state, letter); return self.ruled

    def word(self, unit, last):
        self.ruled = None
        s = inner(self, unit, last)
        chance = LOOK["a" if last is None else "v"]
        if not chance or self.above is None: return s
        same = N.glyphs(s)[0] == self.above
        if same != (last is None) or self.look.random() >= chance: return s  # already as he wants it, or no glance
        c = [x for x in options(unit, self.ruled) if (x[2][0] != self.above if last is None else x[2][0] == self.above)]
        if not c: return s
        COUNT["avoided" if last is None else "echoed"] += 1
        return self.look.choices(c, [x[0] for x in c])[0][1]

    base.table, base.word = table_seen, word


def place(units, q, seed, f):
    """t521's place, with the scribe also seeing the line above in the paragraph."""
    s = N.stream(units, "tab", q); scale = SC.mean_len(s[:20000]) / F.VM_[0] / (1 - f)
    COUNT.clear()  # the trial stream above never looks up
    sc, join = N.Scribe("tab", q, seed), random.Random(f"fuse {seed}")
    sc.coin, sc.look = random.Random(f"near {seed}"), random.Random(f"look {seed}")
    T, truth, i, last = [], [], 0, None
    for sk in F.SK_[0]:
        pg = []
        sc.hist = collections.deque(maxlen=P.W)
        for n, w in sk:
            lines, cur, cl, count = [], [], 0, 0
            while True:
                fuse = bool(f and cur and join.random() < f)
                if count == n and not fuse: break
                if i == len(units): raise RuntimeError("plaintext used up")
                u = units[i]; i += 1
                if not cur: last = None
                sc.above = None
                if lines and cur and not fuse:
                    up = lines[-1]
                    sc.above = up[cover(up, offsets(up)[0], sum(len(x) + 1 for x in cur))][0]
                x = N.glyphs(sc.word(u, last))
                if fuse:
                    cur[-1] += x; truth[-1] += u
                else:
                    if cur and cl + len(x) > w * scale:
                        lines.append(cur); cur, cl = [], 0
                        sc.above = lines[-1][0][0]
                        x = N.glyphs(sc.word(u, None))
                    cur.append(x); truth.append(u); count += 1
                sc.hist.append(x)
                cl += len(x); last = x[-1]
            lines.append(cur); pg.append(lines)
        T.append(pg)
    return T, truth


def setup():
    C.setup(); K.T8.edits = K.edits
    hook_look(); F.place = place


def generate(L, seed, a, v):
    LOOK.update(a=a, v=v)
    (T, truth), cell = S.generate(("full", L, seed))
    return T, truth, cell


# the four traits; a text is pages -> paragraphs -> lines -> words

def view(T, L):
    """Echo lines as t328.lines gives them, and paragraphs as t325.build gives them. Generated text has no drawing gaps."""
    lines, paras = [], []
    for pi, pg in enumerate(T):
        for para in pg:
            ls = [[tuple(w) for w in ln] for ln in para]
            paras.append(dict(page=pi, sec=None, lines=ls))
            lines += [(L, str(pi), ws, [False] * len(ws), i == 0, i == len(ls) - 1) for i, ws in enumerate(ls)]
    return lines, paras


def echo(lines, r=None):
    res, peak = E.measure(lines, r or random.Random(358))
    return {"echo": res[0][1], "echo_z": res[0][2], "peak": peak, "n": res[0][0]}


# Only the two cells scored are counted. The pairings before them stay, so the random stream and the
# numbers are those of the full screen.
Q.T.PAIRINGS = {"word i -> word i+1": [("word", "word")], "word i -> word i+2": [], "word i -> word i+3": [],
                "line start -> next line start": [("F", "F")]}


def openings(paras, L):
    rec = {(d["pairing"], d["fx"], d["fy"]): d for d in Q.T.screen(paras, (7 if L == "A" else 1007) + 13)}
    o, w = rec["line start -> next line start", "F", "F"], rec["word i -> word i+1", "word", "word"]
    return {"open": o["same_O"] / o["same_E"], "mi_z": o["mi_z"], "word": w["same_O"] / w["same_E"], "word_n": w["same_O"]}


def four(lines, paras, L): return {**echo(lines), **openings(paras, L)}


def dump(T, stem):
    stem.parent.mkdir(parents=True, exist_ok=True)
    Path(f"{stem}.lines.jsonl").write_text(F.dump(T)); Path(f"{stem}.layout.json").write_text(S22.layout(T))


def load(stem):
    it = iter(json.loads(x) for x in Path(f"{stem}.lines.jsonl").read_text().splitlines())
    lay = json.loads(Path(f"{stem}.layout.json").read_text())
    T = [[[[tuple(w) for w in next(it)] for _ in para] for para in pg] for pg in lay]
    assert all(len(ln) == n for pg, lg in zip(T, lay) for para, lp in zip(pg, lg) for ln, n in zip(para, lp))
    return T


def stem(arm, L, seed, a, v):
    if arm == "verdict": return OUT / f"{L}_seed{seed}"
    if arm == "base": return OUT / "base" / f"{L}_seed{seed}"
    return OUT / "fit" / f"a{round(a * 100):02d}_v{round(v * 100):02d}_{L}_seed{seed}"


def score(T, L):
    x = S.measure(T, L)
    x["misses"] = T448.misses(x["t448"], S.VOY[L]["t448"])
    x["four"] = four(*view(T, L), L)
    return x


def run(job):
    arm, L, seed, a, v = job
    if arm == "old": return job, score(load(RES / f"t535/{L}_seed{seed}"), L)
    try: T, truth, cell = generate(L, seed, a, v)
    except RuntimeError as e: return job, {"undecodable": str(e)}
    habits = dict(COUNT, lines=sum(len(p) for pg in T for p in pg), words=len(SC.words(T)))
    ds = M.desks("revise", L, cell["r"], seed)[0]
    dump(T, stem(*job))
    return job, {"recovered": M.recover(T, truth, L, ds), "shared": S22.shared(ds), "habits": habits, **score(T, L)}


def shuffled(lines, paras, L, i):
    """Line order shuffled inside each paragraph, and apart from that word order inside each line."""
    r = random.Random(f"shuffle {i}")
    order = []
    for p in paras: o = list(range(len(p["lines"]))); r.shuffle(o); order.append(o)
    mixed = [dict(p, lines=[p["lines"][j] for j in o]) for p, o in zip(paras, order)]
    moved, k = [], 0
    for o in order:
        block = lines[k:k + len(o)]; k += len(o)
        moved += [(b[0], b[1], block[j][2], block[j][3], b[4], b[5]) for b, j in zip(block, o)]
    assert k == len(lines)
    words = [dict(p, lines=[r.sample(l, len(l)) for l in p["lines"]]) for p in paras]
    return echo(moved)["echo"], openings(mixed, L)["open"], openings(words, L)["word"]


def plant_openings(paras, r, frac=.5):
    out = [dict(p, lines=[list(l) for l in p["lines"]]) for p in paras]; by = collections.defaultdict(list)
    for pi, p in enumerate(out):
        for li in range(len(p["lines"])): by[p["page"]].append((pi, li))
    for p in out:
        for li in range(1, len(p["lines"])):
            a, b = p["lines"][li - 1], p["lines"][li]
            if a[0][0] == b[0][0] and r.random() < frac:
                c = [(i, j) for i, j in by[p["page"]] if out[i]["lines"][j][0][0] != a[0][0]]
                if c:
                    i, j = r.choice(c); b[0], out[i]["lines"][j][0] = out[i]["lines"][j][0], b[0]
    return out


def plant_echo(lines, r, frac=.1):
    out = [(a, b, list(ws), g, s, e) for a, b, ws, g, s, e in lines]; by = collections.defaultdict(list)
    for i, l in enumerate(out):
        for k in range(1, len(l[2])): by[l[1]].append((i, k))
    for i in range(1, len(out)):
        up, lo = out[i - 1][2], out[i][2]
        if out[i][4] or out[i][1] != out[i - 1][1]: continue
        for k in range(1, len(lo)):
            g = up[cover(up, offsets(up)[0], offsets(lo)[0][k])][0]
            if lo[k][0] != g and r.random() < frac:
                c = [(j, m) for j, m in by[out[i][1]] if j > i and out[j][2][m][0] == g]
                if c:
                    j, m = r.choice(c); lo[k], out[j][2][m] = out[j][2][m], lo[k]
    return out


def med(xs): return statistics.median(xs)


def say(*lines):
    md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)


def save():
    (OUT / "t549.json").write_text(json.dumps(res, indent=1) + "\n")


def stop(verdict):
    res["verdict"] = verdict; save(); print("verdict:", verdict, flush=True); sys.exit()


def controls():
    ok = True
    say("## T549 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "",
        "### 1. The logged Voynich values", "", "| Text | Echo d = 0 | z | Peak | Same opening | MI z | Same word |", "|---|---:|---:|---:|---:|---:|---:|")
    zl = voy_lines(M.vx.REPO / "voynich_20261028/data/ZL3b-n.txt"); hdr = headers(M.vx.REPO); rows = zl_lines(M.vx.REPO)
    r = random.Random(358)  # one stream over A+B, A, B, as t358 ran
    pooled = echo(zl, r)
    voy, views = {}, {}
    say(f"| Voynich A+B | {pooled['echo']:.2f} | {pooled['echo_z']:.1f} | {pooled['peak']:+.3f} | - | - | - |")
    for L in "AB":
        lines = [l for l in zl if l[0] == L]; views[L] = lines, Q.T.build(rows, L, hdr)
        x = voy[L] = {**echo(lines, r), **openings(views[L][1], L)}
        say(f"| Voynich {L} | {x['echo']:.2f} | {x['echo_z']:.1f} | {x['peak']:+.3f} | {x['open']:.2f} | {x['mi_z']:.1f} | {x['word']:.2f} |")
        ok &= all(round(x[k], 3 if k == "peak" else 1 if k == "mi_z" else 2) == t for k, t in LOGGED[L].items())
    ok &= (round(pooled["echo"], 2), round(pooled["echo_z"], 1), round(pooled["peak"], 3)) == (1.10, 7.1, .053)
    res["voynich_four"] = voy; res["voynich_pooled_echo"] = pooled
    say("", f"Equal to the logged values: {'yes' if ok else 'NO'}")

    T = generate("B", 610, 0, 0)[0]
    same = [F.dump(T) == (RES / "t535/B_seed610.lines.jsonl").read_text(), S22.layout(T) == (RES / "t535/B_seed610.layout.json").read_text()]
    ok &= all(same)
    say("", "### 2. a = v = 0 against T535 B seed 610", "",
        f"Lines {'byte-identical' if same[0] else 'DIFFER'}, layout {'byte-identical' if same[1] else 'DIFFERS'}.")

    lines, paras = view(load(RES / "t535/B_seed610"), "B")
    base = four(lines, paras, "B")
    po = openings(plant_openings(paras, random.Random(549)), "B")["open"]
    pe = echo(plant_echo(lines, random.Random(549)))
    found = base["open"] - po >= .20 and pe["peak"] - base["peak"] >= .03
    ok &= found
    say("", "### 3. Planted habits on T535 B seed 610", "", "| Text | Echo d = 0 | Peak | Same opening |", "|---|---:|---:|---:|",
        f"| as saved | {base['echo']:.2f} | {base['peak']:+.3f} | {base['open']:.2f} |",
        f"| planted | {pe['echo']:.2f} | {pe['peak']:+.3f} | {po:.2f} |", "", f"Both found: {found}")

    T, truth, cell = generate("B", 610, 1, 1)
    full = four(*view(T, "B"), "B"); rec = M.recover(T, truth, "B", M.desks("revise", "B", cell["r"], 610)[0])
    full_ok = full["open"] <= .20 and full["peak"] > base["peak"]
    ok &= full_ok
    say("", "### 4. Habits at full strength, B seed 610", "",
        f"Same opening {full['open']:.2f}, echo d = 0 {full['echo']:.2f}, peak {full['peak']:+.3f}; line starts redirected "
        f"{COUNT['avoided']}, mid-line words {COUNT['echoed']}; reader {rec:.2%}. Found: {full_ok}")

    say("", "### 5. Shuffled texts, mean of 3", "", "| Text | Echo d = 0, lines shuffled | Same opening, lines shuffled | Same word, words shuffled | Pass |",
        "|---|---:|---:|---:|---|")
    texts = [("Voynich A", *views["A"], "A"), ("Voynich B", *views["B"], "B")]
    texts += [(f"T535 {L} seed 610", *view(load(RES / f"t535/{L}_seed610"), L), L) for L in "AB"]
    for name, lines, paras, L in texts:
        xs = [shuffled(lines, paras, L, i) for i in range(3)]
        e, o, w = (statistics.mean(c) for c in zip(*xs))
        good = .9 <= e <= 1.1 and .9 <= o <= 1.1 and .85 <= w <= 1.15
        ok &= good
        say(f"| {name} | {e:.2f} | {o:.2f} | {w:.2f} | {'yes' if good else 'NO'} |")
    say("", f"Controls pass: {ok}")
    return ok


def conditions(xs, L):
    """Medians over seeds, and which of the rule's limits fail."""
    m = {k: med([x["four"][k] for x in xs]) for k in ("echo", "peak", "open", "mi_z", "word")}
    m["misses"] = med([len(x["misses"]) for x in xs])
    V = res["voynich_four"][L]
    fails = [n for n, bad in (("echo peak", not PEAK[0] <= m["peak"] <= PEAK[1]), ("same opening", abs(m["open"] - V["open"]) > OPEN_TOL),
                              ("same word", abs(m["word"] - V["word"]) > WORD_TOL), ("misses", m["misses"] > MISS[L])) if bad]
    return m, fails


def key(job): return "|".join(map(str, job))


def jobs(js):
    for j, x in pool.imap_unordered(run, [j for j in js if key(j) not in res["runs"]], 1):
        res["runs"][key(j)] = x; save()
        f = x.get("four", {})
        print(j, x.get("undecodable") or (round(x.get("recovered", 1), 4), {k: round(f[k], 3) for k in ("peak", "open", "word")},
                                         len(x["misses"]), x["misses"]), flush=True)
    return {j: res["runs"][key(j)] for j in js}


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    setup()
    OUT = U.OUT; OUT.mkdir(parents=True, exist_ok=True); RES = HERE.parent / "results"
    done = json.loads((OUT / "t549.json").read_text())["runs"] if (OUT / "t549.json").exists() else {}
    md, res = [], {"runs": done}
    if not controls(): stop("control-failed")
    for L in "AB":
        S.VOY[L] = {"words": SC.words(SC.structure(L))}
        slot = SLOT.score(S.VOY[L]["words"]); m = R.measure(U.V[L])
        S.VOY[L].update(t448=m["t448"], near=m["near"], split=C.joins(SC.words(U.V[L]))[1], gates=C.D9.gate_measures(N.flat(U.V[L])),
                        tok_R=slot["tok_R"], typ_R=slot["typ_R"])
    res["voynich"] = {L: {k: v for k, v in x.items() if k != "words"} for L, x in S.VOY.items()}
    save()
    pool = multiprocessing.get_context("fork").Pool(2)  # forked after S.VOY is set

    jobs([("old", L, s, 0, 0) for L in "BA" for s in OLD])

    fit = jobs([("fit", "B", s, a, v) for a in A_GRID for v in V_GRID for s in FIT])
    cells = {}
    for a in A_GRID:
        for v in V_GRID:
            xs = [fit["fit", "B", s, a, v] for s in FIT]
            if any("undecodable" in x or x["recovered"] < .99 for x in xs): cells[a, v] = None; continue
            m, fails = conditions(xs, "B")
            dist = abs(m["peak"] - .059) / .030 + abs(m["open"] - res["voynich_four"]["B"]["open"]) / OPEN_TOL
            cells[a, v] = {**m, "fails": fails, "distance": dist}
    res["cells"] = {f"{a}|{v}": c for (a, v), c in cells.items()}
    elig = [k for k, c in cells.items() if c]
    if not elig: stop("control-failed")
    a, v = min(elig, key=lambda k: (len(cells[k]["fails"]), cells[k]["distance"], cells[k]["misses"], sum(k)))
    res["chosen"] = {"a": a, "v": v}; save()
    print("chosen a", a, "v", v, flush=True)

    ver = jobs([("verdict", L, s, a, v) for L in "BA" for s in SEEDS])
    jobs([("base", L, s, 0, 0) for L in "BA" for s in SEEDS])
    if any("undecodable" in x or x["recovered"] < .99 or x["shared"] for x in ver.values()): stop("control-failed")
    res["medians"] = {}
    for L in "AB":
        m, fails = conditions([ver["verdict", L, s, a, v] for s in SEEDS], L)
        res["medians"][L] = {**m, "fails": fails}
    stop("refuted" if any(x["fails"] for x in res["medians"].values()) else "favored")
