"""T1833: T535's cipher scribe, changing table groups at each new line. Plan: results/t1833/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t1833_scribe.py REPO BIBLES WORK DL OUTDIR SLOTDL STAGE
STAGE: control | fit | run"""
import collections, csv, itertools, json, math, multiprocessing, os, random, statistics, sys, types
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.modules["numpy"] = types.ModuleType("numpy")  # t586 only counts with it, and the counting is redone here
import t549_glance_habits as G4  # noqa: E402
import t586_openings as T586  # noqa: E402
import t177_183 as D177  # noqa: E402
del sys.modules["numpy"]

S = G4.S
C, M, N, U, R, SC, S22, T448 = S.C, S.M, S.N, S.U, S.R, S.SC, S.S22, S.T448
F, H, P, K, T = C.F, C.H, C.P, S.K, T586.T
RES = HERE.parent / "results"
HEADS = ("k", "t", "p", "f")
PAIRS = (("o", "q"), ("q", "ch"), ("q", "sh"), ("d", "q"))
JUDGED = {"A": ("o>q", "q>ch"), "B": ("q>ch", "q>sh", "d>q")}
FITTED = ("q>ch", "q>sh", "d>q", "gal>gal")
DRAWS, NEG = 2000, 200
FIT_SEEDS, SEEDS, ARMS = (690, 691, 692), range(700, 705), ("t535", "a", "b")
CUR, BASE_PLACE = [None], [None]


def setup():
    C.setup(); K.T8.edits = K.edits
    BASE_PLACE[0] = F.place
    use = M.Desk.use

    def use_desk(d):
        use(d); CUR[0] = d
        if not hasattr(d, "turns"): d.turns, d.groups, d.can = {}, {}, {}

    M.Desk.use = use_desk
    for L in "AB":
        words = SC.words(SC.structure(L))
        slot = S.SLOT.score(words)
        m = R.measure(U.V[L])
        S.VOY[L] = {"words": words, "t448": m["t448"], "near": m["near"], "split": C.joins(SC.words(U.V[L]))[1],
                    "gates": C.D9.gate_measures(N.flat(U.V[L])), "tok_R": slot["tok_R"], "typ_R": slot["typ_R"]}


def alphabet(tab): return sorted({c.split("_")[2] for c in tab})


def turned(desk, k):
    """The quire's desk where each letter is written with the spelling of the k-th letter after it."""
    if not k: return desk
    if k not in desk.turns:
        let = alphabet(desk.G); tab = {}
        for c, s in desk.G.items():
            role, t, a = c.split("_")
            tab[f"{role}_{t}_{let[(let.index(a) - k) % len(let)]}"] = s
        desk.turns[k] = M.Desk(tab)
    return desk.turns[k]


def spells(desk, tabs, unit):
    """Whether the group's tables have a spelling for a letter or pair that no other reading shares."""
    if len(unit) == 1: return True
    if (tabs, unit) not in desk.can:
        pairs = ((f"prefix_{t}_{unit[0]}", f"suffix_{t2}_{unit[1]}") for t in tabs for t2 in tabs)
        desk.can[tabs, unit] = any((w := desk.G[p] + desk.G[q]) not in desk.unigrams
                                   and not any(x != (p, q) for x in desk.catalog.get(w, ())) for p, q in pairs)
    return desk.can[tabs, unit]


def cycle(groups, head, shift, fell, forced):
    """t521.place with a table group per line; the first line of a paragraph takes the first group."""
    def place(units, q, seed, f):
        s = N.stream(units, "tab", q); scale = SC.mean_len(s[:20000]) / F.VM_[0] / (1 - f)
        sc, join = N.Scribe("tab", q, seed), random.Random(f"fuse {seed}")
        sc.coin, mark = random.Random(f"near {seed}"), random.Random(f"head {seed}")
        tables, cards = N.TABLES, N.cipher.CARD_WEIGHTS[False]
        decks, spare = [[] for _ in groups], []
        T_, truth, i, last, base = [], [], 0, None, None

        def write(u, last, k):
            nonlocal spare
            desk = turned(base, k if shift else 0); desk.use()
            tabs = tuple(groups[k])
            N.TABLES, N.cipher.CARD_WEIGHTS[False] = list(tabs), {t: v for t, v in cards.items() if t in tabs}
            P.CANDS = desk.groups.setdefault(tabs, {})
            if spells(desk, tabs, u):
                sc.deck = decks[k]
                sc.table = lambda c, state, letter: t if (t := N.Scribe.table(sc, c, state, letter)) in tabs else None
                try: x = sc.word(u, last)
                except RuntimeError:  # a small deck deals its cards in turn and may never deal the pair
                    x = sc.rnd.choice(P.candidates(u))[0]; forced.append(u)
                decks[k] = sc.deck; del sc.table
            else:
                N.TABLES, N.cipher.CARD_WEIGHTS[False] = tables, cards
                P.CANDS, sc.deck = desk.spell, spare
                x = sc.word(u, last); spare = sc.deck; fell.append(u)
            return N.glyphs(x)

        try:
            for sk in F.SK_[0]:
                base = CUR[0]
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
                        x = write(u, last, len(lines) % len(groups))
                        if head and not lines and not cur: x = (mark.choice(HEADS),) + x
                        if fuse:
                            cur[-1] += x; truth[-1] += u
                        else:
                            if cur and cl + len(x) > w * scale:
                                lines.append(cur); cur, cl = [], 0
                                x = write(u, None, len(lines) % len(groups))
                            cur.append(x); truth.append(u); count += 1
                        sc.hist.append(x)
                        cl += len(x); last = x[-1]
                    lines.append(cur); pg.append(lines)
                T_.append(pg)
        finally:
            N.TABLES, N.cipher.CARD_WEIGHTS[False] = tables, cards
        return T_, truth
    return place


def generate(L, seed, groups=None, head=True, shift=False):
    """groups None is T535 itself."""
    fell, forced = [], []
    F.place = cycle(groups, head, shift, fell, forced) if groups else BASE_PLACE[0]
    try: (T_, truth), cell = S.generate(("full", L, seed))
    finally: F.place = BASE_PLACE[0]
    ds, count = M.desks("revise", L, cell["r"], seed)
    return T_, truth, ds, count, (len(fell), len(forced))


def traits(T_, L):
    x = S.measure(T_, L)
    x["misses"] = T448.misses(x["t448"], S.VOY[L]["t448"])
    return x


def committed(T_, truth, L, ds, count):
    """The values T535 committed for a run."""
    return {"recovered": M.recover(T_, truth, L, ds), "shared": S22.shared(ds), "habit": H.COUNT["habit"],
            "edges_changed": sum(K.ends(s) != K.ends(M.BASE[c]) for d in ds for c, s in d.G.items()),
            "codes_changed": sum(s != M.BASE[c] for c, s in ds[-1].G.items()), **count, **traits(T_, L)}


def headless(ln, i): return [ln[0][1:]] + ln[1:] if i == 0 else ln


def stripped(T_):
    return [[[headless(ln, i) for i, ln in enumerate(para)] for para in pg] for pg in T_]


def read_back(T_, truth, L, ds, G, state):
    """Share of letters read with the gallows head stripped: by each line's own desk if state, else by the
    fixed key, over all lines and over the lines whose cycle position is above 0."""
    got, keep, j = [], [], 0
    for p, pg in enumerate(T_):
        desk = ds[M.QUIRES[L][p]]
        for para in pg:
            for i, ln in enumerate(para):
                turned(desk, i % G if state else 0).use()
                out = R.read_line(headless(ln, i), M.FRAC, F.Q[L])
                if i % G: keep += range(j, j + len(out))
                got += out; j += len(out)
    assert j == len(truth)
    return F.share_right(got, truth), F.share_right([got[x] for x in keep], [truth[x] for x in keep])


# T586's statistics in plain Python

def pages_of(paras):
    """Per page, each line's opening glyph and its place in its paragraph."""
    pages = {}
    for p in paras:
        pages.setdefault(p["page"], []).extend((l[0][0], i) for i, l in enumerate(p["lines"]))
    return list(pages.values())


def directed(pages):
    """O and exact E under lines shuffled within the page."""
    O, E = collections.Counter(), collections.Counter()
    for pg in pages:
        for (a, _), (b, _) in zip(pg, pg[1:]):
            O[f"{a}>{b}"] += 1
            O["gal>gal"] += a in T586.GAL and b in T586.GAL
        n = len(pg)
        if n < 2: continue
        c = collections.Counter(g for g, _ in pg); gal = sum(v for g, v in c.items() if g in T586.GAL)
        for a, b in PAIRS: E[f"{a}>{b}"] += (c[a] * c[b] - (a == b) * c[a]) / n
        E["gal>gal"] += gal * (gal - 1) / n
    keys = [f"{a}>{b}" for a, b in PAIRS] + ["gal>gal"]
    return {k: {"O": O[k], "E": E[k], "oe": O[k] / E[k] if E[k] else None} for k in keys}


def mi(c):
    n = sum(c.values()); a, b = collections.Counter(), collections.Counter()
    for (x, y), v in c.items(): a[x] += v; b[y] += v
    return sum(v / n * math.log2(v * n / (a[x] * b[y])) for (x, y), v in sorted(c.items())) if n else 0.0


def opening_mi(pages):
    """MI of above x below over all pairs, and over paragraph line 1 to line 2."""
    every, first = collections.Counter(), collections.Counter()
    for pg in pages:
        for (a, i), (b, j) in zip(pg, pg[1:]):
            every[a, b] += 1
            if i == 0 and j > 0: first[a, b] += 1
    return {"all": mi(every), "l1": mi(first)}


def null_mi(pages):
    r, copy = random.Random(586), [list(pg) for pg in pages]
    out = {"all": [], "l1": []}
    for _ in range(DRAWS):
        for pg in copy: r.shuffle(pg)
        for k, v in opening_mi(copy).items(): out[k].append(v)
    return {k: (statistics.mean(v), statistics.pstdev(v)) for k, v in out.items()}


def z(v, ref): return (v - ref[0]) / (ref[1] or 1e-9)


def ties(pages):
    null, obs = null_mi(pages), opening_mi(pages)
    return {"pairs": directed(pages), "mi": {k: {"mi": v, "z": z(v, null[k])} for k, v in obs.items()}}


def manuscript():
    T.mx.setup(sys.argv[1], sys.argv[4])
    rows, hdr = T.zl_lines(M.vx.REPO), T.headers(M.vx.REPO)
    return {L: ties(pages_of(T.build(rows, L, hdr))) for L in "AB"}


def distance(pairs, target):
    return sum(abs(math.log((pairs[k]["O"] + .5) / (pairs[k]["E"] + .5) / target[k])) for k in FITTED)


def dump_json(name, x): (OUT / name).write_text(json.dumps(x, indent=1, sort_keys=True) + "\n")


def pool(): return multiprocessing.get_context("fork").Pool(2)


# ---------------------------------------------------------------- controls

def js_over_set(a, b):
    """t156_161.js as it ran for T535, before 7977b73d fixed the order of its sum."""
    na, nb = sum(a.values()), sum(b.values()); d = 0
    for k in set(a) | set(b):
        p, q = a[k] / na, b[k] / nb; m = (p + q) / 2
        d += (p * math.log2(p / m) if p else 0) + (q * math.log2(q / m) if q else 0)
    return d / 2


def control_job(L):
    saved = RES / f"t535/{L}_seed610"
    lines, layout = Path(f"{saved}.lines.jsonl").read_text(), Path(f"{saved}.layout.json").read_text()
    T_, truth, ds, count, _ = generate(L, 610)
    one = {"lines": F.dump(T_) == lines, "layout": S22.layout(T_) == layout}
    new = json.loads(json.dumps(committed(T_, truth, L, ds, count)))
    old = json.loads((RES / "t535/t535.json").read_text())["runs"][f"full|{L}|610"]
    one["values"] = {k: new.get(k) == v for k, v in old.items()}
    now, D177.js = D177.js, js_over_set
    past = {**new, **json.loads(json.dumps(traits(T_, L)))}
    D177.js = now
    one["old_sum"] = {k: past.get(k) == v for k, v in old.items()}
    one["rho"] = [new["t448"]["drift"][0], old["t448"]["drift"][0]]
    one["only_rho"] = {**new, "t448": {**new["t448"], "drift": [one["rho"][1], new["t448"]["drift"][1]]}} == {**new, **old}
    cyc = generate(L, 610, groups=[N.TABLES], head=False)[0]
    two = {"lines": F.dump(cyc) == lines, "layout": S22.layout(cyc) == layout}

    pages = pages_of(G4.view(T_, L)[1]); base, null = directed(pages), null_mi(pages)
    oe, zs = collections.defaultdict(list), []
    for i in range(NEG):
        r = random.Random(f"neg {i}")
        mixed = [r.sample(pg, len(pg)) for pg in pages]
        d = directed(mixed)
        for a, b in PAIRS:
            k = f"{a}>{b}"
            if base[k]["E"] >= 2: oe[k].append(d[k]["O"] / base[k]["E"])
        zs.append(abs(z(opening_mi(mixed)["all"], null["all"])))
    four = {"oe": {k: statistics.mean(v) for k, v in oe.items()}, "E": {k: v["E"] for k, v in base.items()},
            "mean_abs_z": statistics.mean(zs)}
    return L, {"one": one, "two": two, "four": four, "misses": new["misses"], "recovered": new["recovered"]}


def control():
    with pool() as p: res = dict(p.map(control_job, "BA", 1))
    ms = manuscript()
    third = {}
    for L in "AB":
        old = {(r["above"], r["below"]): r for r in csv.DictReader(open(RES / f"t586/pairs_{L}.csv"))}
        for k in JUDGED[L]:
            o, new = old[tuple(k.split(">"))], ms[L]["pairs"][k]
            se = abs(int(o["O"]) - float(o["E"])) / abs(float(o["z"])) / math.sqrt(2000)
            third[f"{L} {k}"] = {"O": new["O"], "O_t586": int(o["O"]), "E": new["E"], "E_t586": float(o["E"]), "se": se,
                                     "pass": new["O"] == int(o["O"]) and abs(new["E"] - float(o["E"])) <= max(4 * se, .005)}
        g = ms[L]["pairs"]["gal>gal"]["oe"]
        third[f"{L} gal>gal"] = {"oe": g, "oe_t586": {"A": .30, "B": .55}[L], "pass": round(g, 2) == {"A": .30, "B": .55}[L]}
    ok = {"1": all(x["one"]["lines"] and x["one"]["layout"] and all(x["one"]["old_sum"].values()) and x["one"]["only_rho"]
                   for x in res.values()),
          "2": all(all(x["two"].values()) for x in res.values()),
          "3": all(x["pass"] for x in third.values()),
          "4": all(.9 <= v <= 1.1 for x in res.values() for v in x["four"]["oe"].values())
               and all(x["four"]["mean_abs_z"] <= 2 for x in res.values())}
    dump_json("controls.json", {"pass": ok, "arms": res, "instrument": third, "manuscript": ms})
    md = ["## T1833 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "",
          "### 1. The harness against T535, seed 610", "",
          "| Lang | Lines | Layout | Equal, current code | Equal, old sum | Drift rho now | Committed | Misses | Letters read |",
          "|---|---|---|---:|---:|---:|---:|---|---:|"]
    md += [f"| {L} | {'identical' if x['one']['lines'] else 'DIFFER'} | {'identical' if x['one']['layout'] else 'DIFFERS'} | "
           f"{sum(x['one']['values'].values())}/{len(x['one']['values'])} | {sum(x['one']['old_sum'].values())}/{len(x['one']['old_sum'])} | "
           f"{x['one']['rho'][0]:.6f} | {x['one']['rho'][1]:.6f} | {', '.join(x['misses'])} | {x['recovered']:.2%} |"
           for L, x in sorted(res.items())]
    md += ["", "### 2. Cycle code with one group of all six tables and no head, seed 610", "", "| Lang | Lines | Layout |", "|---|---|---|"]
    md += [f"| {L} | {'identical' if x['two']['lines'] else 'DIFFER'} | {'identical' if x['two']['layout'] else 'DIFFERS'} |"
           for L, x in sorted(res.items())]
    md += ["", "### 3. The T586 code here on the manuscript", "", "| Lang and pair | O | O in T586 | E exact | E in T586 | Pass |",
           "|---|---:|---:|---:|---:|---|"]
    md += [f"| {k} | {x['O']} | {x['O_t586']} | {x['E']:.2f} | {x['E_t586']:.2f} | {'yes' if x['pass'] else 'NO'} |"
           for k, x in third.items() if "O" in x]
    md += ["", "| Lang | Gallows after gallows O/E | In T586 | Pass |", "|---|---:|---:|---|"]
    md += [f"| {k.split()[0]} | {x['oe']:.3f} | {x['oe_t586']:.2f} | {'yes' if x['pass'] else 'NO'} |" for k, x in third.items() if "oe" in x]
    md += ["", "### 4. T535 seed 610 with line order shuffled within pages, 200 shuffles", "",
           "| Lang | " + " | ".join(f"{a}>{b} O/E (E)" for a, b in PAIRS) + " | Mean absolute MI z |", "|---|" + "---:|" * 5]
    md += [f"| {L} | " + " | ".join(f"{x['four']['oe'][k]:.3f} ({x['four']['E'][k]:.1f})" if k in x["four"]["oe"] else "not judged"
                                    for k in (f"{a}>{b}" for a, b in PAIRS)) + f" | {x['four']['mean_abs_z']:.2f} |"
           for L, x in sorted(res.items())]
    md += ["", "| Control | Pass |", "|---|---|"] + [f"| {k} | {'yes' if v else 'NO'} |" for k, v in ok.items()]
    (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md), flush=True)
    if not all(ok.values()): sys.exit("control-failed: nothing scored")


# ---------------------------------------------------------------- fit

def partitions(items, g):
    if not items:
        if g == 0: yield []
        return
    x, rest = items[0], items[1:]
    for p in partitions(rest, g - 1): yield [(x,)] + p
    for p in partitions(rest, g):
        for i in range(len(p)): yield p[:i] + [(x,) + p[i]] + p[i + 1:]


def candidates():
    return [o for g in (3, 4, 6) for p in partitions(tuple(N.TABLES), g) for o in itertools.permutations(p)]


def name(order): return "|".join("+".join(b) for b in order)


def parse(text): return [tuple(b.split("+")) for b in text.split("|")]


def screen_job(job):
    text, seed, full = job
    try: T_, _, _, _, fell = generate("B", seed, groups=parse(text))
    except RuntimeError as e: return job, {"undecodable": str(e)}
    pairs = directed(pages_of(G4.view(T_, "B")[1]))
    x = {"D": distance(pairs, TARGET), "pairs": pairs, "fell": fell[0], "forced": fell[1]}
    if full: x["misses"] = traits(T_, "B")["misses"]
    return job, x


def fit():
    ctl = json.loads((OUT / "controls.json").read_text())
    assert all(ctl["pass"].values())
    TARGET.update({k: v["oe"] for k, v in ctl["manuscript"]["B"]["pairs"].items()})
    cands = [name(o) for o in candidates()]
    assert collections.Counter(len(parse(c)) for c in cands) == {3: 540, 4: 1560, 6: 720}
    done = {}
    with pool() as p:
        for n, (job, x) in enumerate(p.imap_unordered(screen_job, [(c, FIT_SEEDS[0], False) for c in cands], 1), 1):
            done[job[0]] = x
            if n % 200 == 0: print("screened", n, flush=True)
        rank = lambda c: (done[c].get("D", math.inf), len(parse(c)), c)
        finalists = [c for g in (3, 4, 6) for c in sorted((c for c in cands if len(parse(c)) == g), key=rank)[:4]]
        jobs = [(c, s, True) for c in finalists for s in FIT_SEEDS]
        full = dict(p.map(screen_job, jobs, 1))
    table = []
    for c in finalists:
        xs = [full[c, s, True] for s in FIT_SEEDS]
        if any("undecodable" in x for x in xs): continue
        table.append({"order": c, "G": len(parse(c)), "D": [x["D"] for x in xs], "mean_D": statistics.mean(x["D"] for x in xs),
                      "misses": [x["misses"] for x in xs], "median_misses": statistics.median(len(x["misses"]) for x in xs),
                      "total_misses": sum(len(x["misses"]) for x in xs), "fell": [x["fell"] for x in xs], "forced": [x["forced"] for x in xs],
                      "oe": {k: [x["pairs"][k]["oe"] for x in xs] for k in FITTED}})
    kept = [r for r in table if r["median_misses"] <= 2]
    best = min(kept, key=lambda r: (r["mean_D"], r["G"], r["order"])) if kept else \
        min(table, key=lambda r: (r["total_misses"], r["mean_D"], r["G"], r["order"]))
    with open(OUT / "screen.csv", "w", newline="") as h:
        w = csv.writer(h, lineterminator="\n"); w.writerow(["G", "order", "D", *FITTED, "words_from_all_tables", "words_drawn_directly"])
        for c in sorted(cands, key=rank):
            x = done[c]
            w.writerow([len(parse(c)), c, *([f"{x['D']:.4f}", *(f"{x['pairs'][k]['oe']:.3f}" for k in FITTED), x["fell"], x["forced"]]
                                            if "D" in x else ["undecodable"])])
    dump_json("fit.json", {"target": TARGET, "finalists": table, "chosen": best["order"], "within_two_misses": bool(kept)})
    md = ["## T1833 fit: G and group order, B seeds 690 to 692", "",
          f"Screened {len(cands)} scribes at seed 690 (`screen.csv`). Manuscript B O/E: "
          + ", ".join(f"{k} {TARGET[k]:.2f}" for k in FITTED) + ".", "",
          "| G | Order | Mean D | " + " | ".join(f"{k} O/E" for k in FITTED) + " | Median misses | Misses by seed |",
          "|---:|---|---:|" + "---:|" * 5 + "---|"]
    md += [f"| {r['G']} | `{r['order']}` | {r['mean_D']:.2f} | " + " | ".join(f"{statistics.mean(r['oe'][k]):.2f}" for k in FITTED)
           + f" | {r['median_misses']} | {'; '.join(', '.join(m) or '-' for m in r['misses'])} |"
           for r in sorted(table, key=lambda r: (r["mean_D"], r["order"]))]
    md += ["", f"Chosen: G = {best['G']}, `{best['order']}`."]
    (OUT / "fit.md").write_text("\n".join(md) + "\n"); print("\n".join(md), flush=True)


# ---------------------------------------------------------------- held-out

def run_job(job):
    arm, L, seed = job
    groups = None if arm == "t535" else parse(CHOSEN[0])
    try: T_, truth, ds, count, fell = generate(L, seed, groups=groups, shift=arm == "b")
    except RuntimeError as e: return job, {"undecodable": str(e)}
    x = {"habit": H.COUNT["habit"], "fell": fell[0], "forced": fell[1], "words": len(SC.words(T_)), "lines": len(N.flat(T_)), **traits(T_, L)}
    lines, paras = G4.view(T_, L)
    x["four"] = G4.four(lines, paras, L)
    x.update(ties(pages_of(paras)))
    if groups:
        x["recovered"] = M.recover(stripped(T_), truth, L, ds)
        (OUT / f"{arm}_{L}_seed{seed}.lines.jsonl").write_text(F.dump(T_))
        (OUT / f"{arm}_{L}_seed{seed}.layout.json").write_text(S22.layout(T_))
    else:
        x["recovered"] = M.recover(T_, truth, L, ds)
    if arm == "b":
        x["recovered_shifted_lines"] = read_back(T_, truth, L, ds, len(groups), False)[1]
        x["recovered_line_state"] = read_back(T_, truth, L, ds, len(groups), True)[0]
    return job, json.loads(json.dumps(x))


def run():
    ctl, chosen = (json.loads((OUT / f).read_text()) for f in ("controls.json", "fit.json"))
    assert all(ctl["pass"].values())
    CHOSEN.append(chosen["chosen"])
    old = json.loads((RES / "t549/t549.json").read_text())
    jobs = [(arm, L, s) for arm in ARMS for L in "BA" for s in SEEDS]
    res = {}
    with pool() as p:
        for job, x in p.imap_unordered(run_job, jobs, 1):
            res["|".join(map(str, job))] = x
            print(job, x.get("undecodable") or (len(x["misses"]), x["misses"], round(x["recovered"], 4), round(x["four"]["mi_z"], 1)), flush=True)
    base = [(k, x) for k, x in res.items() if k.startswith("t535|") and "undecodable" not in x]
    seven = {k: all(x[f] == old["runs"][f"base|{k.split('|', 1)[1]}|0|0"][f] for f in ("recovered", "misses", "four")) for k, x in base}
    shifted = [x for k, x in res.items() if k.startswith("b|") and "undecodable" not in x]
    checks = {"5": all(x["recovered_line_state"] >= .99 for x in shifted),
              "6": all(x["recovered_shifted_lines"] < .5 for x in shifted),
              "7": len(seven) == 10 and all(seven.values())}
    voy = {L: {"t448": S.VOY[L]["t448"], "four": old["voynich_four"][L], **ctl["manuscript"][L]} for L in "AB"}
    dump_json("t1833.json", {"order": CHOSEN[0], "pass": checks, "voynich": voy, "runs": res})
    report(res, voy, checks)


def trait(k, vs):
    if not vs: return "-"
    if k == "drift": return T448.fmt(k, [statistics.median(v[i] for v in vs) for i in (0, 1)])
    return f"{T448.fmt(k, statistics.median(vs))} ({T448.fmt(k, min(vs))} to {T448.fmt(k, max(vs))})"


def report(res, voy, checks):
    order = CHOSEN[0]

    def span(xs, f):
        xs = [v for v in xs if v is not None]
        if not xs: return "-"
        m, lo, hi = (f.format(v) for v in (statistics.median(xs), min(xs), max(xs)))
        return m if lo == hi else f"{m} ({lo} to {hi})"

    md = ["## T1833 held-out results, seeds 700 to 704", "",
          f"Group order: `{order}` (G = {len(parse(order))}). Each cell is the median over seeds, with the range.", "",
          "| Control | Pass |", "|---|---|"] + [f"| {k} | {'yes' if v else 'NO'} |" for k, v in checks.items()]
    if not (checks["5"] and checks["6"]): md += ["", "**Arm (b) is void** (control 5 or 6 failed). Its columns are for information only."]
    if not checks["7"]: md += ["", "**The T535 column is void** (control 7 failed)."]
    head = "| Measure | Manuscript | T535 | Arm (a) | Arm (b) |"
    for L in "BA":
        runs = {a: [x for s in SEEDS if "undecodable" not in (x := res[f"{a}|{L}|{s}"])] for a in ARMS}
        cols = lambda get, f: " | ".join(span([get(x) for x in runs[a]], f) if len(runs[a]) >= 3 else "undecodable" for a in ARMS)
        md += ["", f"### Currier {L}", "", "12 traits of T448. In brackets after a cell: seeds that miss the trait.", "", head,
               "|---|---:|---:|---:|---:|"]
        for k in T448.KEYS:
            cells = [trait(k, [x["t448"][k] for x in runs[a]]) + (f" [{n}]" if (n := sum(k in x["misses"] for x in runs[a])) else "")
                     for a in ARMS]
            md.append(f"| {SC.LABEL[k]} | {T448.fmt(k, voy[L]['t448'][k])} | " + " | ".join(cells) + " |")
        md.append(f"| Traits missed (of 12) | - | {cols(lambda x: len(x['misses']), '{:g}')} |")
        md += ["", "Line above.", "", head, "|---|---:|---:|---:|---:|"]
        rows = [("Echo at distance 0 (T549)", lambda x: x["four"]["echo"], "{:.2f}"),
                ("Echo peak (T549)", lambda x: x["four"]["peak"], "{:+.3f}"),
                ("Same-opening O/E (T549)", lambda x: x["four"]["open"], "{:.2f}"),
                ("Opening MI z, inside paragraphs (T549)", lambda x: x["four"]["mi_z"], "{:.1f}"),
                ("Same word twice O/E (T549)", lambda x: x["four"]["word"], "{:.2f}")]
        md += [f"| {n} | {f.format(get(voy[L]))} | {cols(get, f)} |" for n, get, f in rows]
        for k in [f"{a}>{b}" for a, b in PAIRS] + ["gal>gal"]:
            v = voy[L]["pairs"][k]
            md.append(f"| {'Gallows after gallows' if k == 'gal>gal' else 'Opening ' + k} O/E (O) | {v['oe']:.2f} ({v['O']}) | "
                      + " | ".join(f"{span([x['pairs'][k]['oe'] for x in runs[a]], '{:.2f}')} ; O {span([x['pairs'][k]['O'] for x in runs[a]], '{:g}')}"
                                   for a in ARMS) + " |")
        for k, label in (("all", "all pairs"), ("l1", "line 1 to line 2")):
            for q, f in (("mi", "{:.3f}"), ("z", "{:.1f}")):
                get = lambda x, k=k, q=q: x["mi"][k][q]
                md.append(f"| Opening MI{' z' if q == 'z' else ' (bits)'}, {label} (T586) | {f.format(get(voy[L]))} | {cols(get, f)} |")
        md += ["", "Reading and writing.", "", "| Measure | T535 | Arm (a) | Arm (b) |", "|---|---:|---:|---:|",
               f"| Letters read by the fixed key | {cols(lambda x: x['recovered'], '{:.2%}')} |",
               f"| Letters read by the fixed key, lines with k > 0 | - | - | {span([x['recovered_shifted_lines'] for x in runs['b']], '{:.2%}')} |",
               f"| Letters read by the line-state reader | - | - | {span([x['recovered_line_state'] for x in runs['b']], '{:.2%}')} |",
               f"| Words drawn from all six tables | {cols(lambda x: x['fell'], '{:g}')} |",
               f"| Group pairs the deck never dealt | {cols(lambda x: x['forced'], '{:g}')} |",
               f"| Lines | {cols(lambda x: x['lines'], '{:g}')} |",
               f"| Words | {cols(lambda x: x['words'], '{:g}')} |"]
    (OUT / "t1833.md").write_text("\n".join(md) + "\n"); print("\n".join(md), flush=True)


TARGET, CHOSEN = {}, []

if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") in ("0", "1") and not sys.flags.ignore_environment
    assert sys.argv[7] == "run" or os.environ["PYTHONHASHSEED"] == "0"  # the old sum of control 1 needs seed 0
    setup()
    OUT = Path(sys.argv[5]); OUT.mkdir(parents=True, exist_ok=True)
    {"control": control, "fit": fit, "run": run}[sys.argv[7]]()
