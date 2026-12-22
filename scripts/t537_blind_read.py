"""T537: can a T533-type cipher be read blind? Plan: results/t537/plan.md.
truth: regenerate T533's seed 600 texts, check them byte for byte and record each unit's glyphs and letter.
solve: T436's Naibbe branch on those texts, with the k commonest word types given as a crib.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t537_blind_read.py REPO BIBLES WORK DL OUTDIR truth
       python3 -I -B t537_blind_read.py REPO BIBLES WORK DL OUT.jsonl solve MOVES RESTARTS A|B K[,K...]"""
import collections, json, os, random, sys, time, types
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
RES, SEED = HERE.parent / "results", 600


def split(spelling, letters, G, glyphs):
    """The unit split of one cipher word under the quire's tables G, and how it was found."""
    if len(letters) == 1: return (("U", spelling),), "unigram"
    pre = {s for c, s in G.items() if c.startswith("prefix_") and c.endswith("_" + letters[0])}
    suf = [glyphs(s) for c, s in G.items() if c.startswith("suffix_") and c.endswith("_" + letters[1])]
    w = glyphs(spelling)
    cuts = [k for k in range(1, len(w)) if "".join(w[:k]) in pre]
    hits, how = [k for k in cuts if w[k:] in suf], "exact"
    if not hits: hits, how = [k for k in cuts if any(w[k:-1] == s[:-1] for s in suf)], "modified"
    assert hits, (spelling, letters)
    if len(hits) > 1: how = "ambiguous"
    k = hits[0]
    return (("P", "".join(w[:k])), ("S", "".join(w[k:]))), how


def truth():
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out = Path(sys.argv[5]).resolve(); out.mkdir(parents=True, exist_ok=True)
    sys.argv[6:] = [sys.argv[4]]  # T533's imports expect SLOTDL here
    import t533_edge_card as X
    M, C, P, E, T8 = X.M, X.C, X.P, X.E, X.T8
    M.R.setup(); C.hook(); M.F.place = P.place; M.Desk.use = X.use
    M.N.glyphs = M.glyphs; M.BASE.update(M.N.G)
    for role in M.ROLES:
        M.GRAMMAR[role] = set().union(*(T8.pairs(M.glyphs(s)) for c, s in M.BASE.items() if X.M.column(c) == role))
    for L in "AB": M.QUIRES[L] = M.quires(L)
    M.STRICT, T8.edits, E.EDGE = True, E.edits, True
    kept = []  # the scribe puts every spelling he keeps, and no discarded one, into the words in view

    class View(collections.deque):
        def append(self, x): kept.append(x); super().append(x)

    P.collections = types.SimpleNamespace(deque=View)
    h = json.loads((RES / "t533/t533.json").read_text())["chosen"]
    units = M.U.UNITS["Latin"]
    for L in "BA":
        kept.clear(); M.DESKS.clear()
        T, tr = X.text(L, h, X.R_REV, SEED)
        assert M.F.dump(T) == (RES / f"t533/{L}_seed{SEED}.lines.jsonl").read_text(), "lines differ"
        assert E.P.layout(T) == (RES / f"t533/{L}_seed{SEED}.layout.json").read_text(), "layout differs"
        ds = M.desks("revise", L, X.R_REV, SEED)[0]
        recovered = M.recover(T, tr, L, ds)
        pages, letters, how, i, it = [], [], collections.Counter(), 0, iter(tr)
        for p, page in enumerate(T):
            G, words = ds[M.QUIRES[L][p]].G, []
            for tok in (w for para in page for ln in para for w in ln):
                want, got, seen, word = next(it), "", (), []
                while got != want:
                    u, x = units[i], tuple(kept[i]); i += 1
                    us, k = split("".join(x), u, G, M.glyphs)
                    got += u; seen += x; word += us; how[k] += 1
                    assert want.startswith(got), (want, got)
                assert seen == tuple(tok), (tok, seen)
                assert "".join(s for _, s in word) == "".join(tok)
                words.append(word); letters.append(want)
            pages.append(words)
        assert i == len(kept) and next(it, None) is None
        flat = "".join(letters)
        row = dict(section=L, seed=SEED, h=h, oracle=recovered, tokens=len(letters), letters=len(flat),
                   units_per_token=dict(sorted(collections.Counter(len(w) for pg in pages for w in pg).items())),
                   splits=dict(how))
        (out / f"{L}{SEED}.truth.json").write_text(json.dumps({**row, "truth": flat, "pages": pages}, separators=(",", ":")) + "\n")
        print(json.dumps(row), flush=True)
        assert recovered >= .99, "control-failed: oracle reader under 99%"


def solve():
    import t436_order5_diag as D
    H, S, C, O = D.H, D.S, D.C, D.O
    repo, bib, dl, out = (Path(sys.argv[i]).resolve() for i in (1, 2, 4, 5))
    moves, restarts, L, ks = int(sys.argv[7]), int(sys.argv[8]), sys.argv[9], [int(k) for k in sys.argv[10].split(",")]
    assert S.RUST, "set VOYNICH_ANNEAL"
    S.MOVES, S.RESTARTS = moves, restarts
    D.init((repo, bib, dl), moves, restarts); D.mx.setup(str(repo), str(dl))
    X = json.loads((RES / f"t537/{L}{SEED}.truth.json").read_text())
    truth, tpages = X["truth"], [[tuple(map(tuple, w)) for w in pg] for pg in X["pages"]]
    name = lambda w: "".join(u[1] for u in w)
    occ, it = collections.defaultdict(list), iter(truth)  # word type -> (units, letters) at each occurrence
    for w in (w for pg in tpages for w in pg): occ[name(w)].append((w, "".join(next(it) for _ in w)))
    rank = sorted(occ, key=lambda t: (-len(occ[t]), t))
    out.parent.mkdir(parents=True, exist_ok=True)
    for k in ks:
        start = time.time()
        rnd = random.Random(f"{H.SEED}-mdl-t537-{L}{SEED}")
        lm = O.lm_from(H.bible_letters(bib, "Latin", "tail"))
        bp = H.segment([[tuple(H.G.findall(name(w))) for w in pg] for pg in tpages], "mdl", rnd)
        crib = {t: collections.Counter(occ[t]).most_common(1)[0][0] for t in rank[:k]}
        split_match = sum(name_ == [u[1] for u in bw] for tpg, bpg in zip(tpages, bp)
                          for name_, bw in zip(([u[1] for u in w] for w in tpg), bpg)) / sum(map(len, tpages))
        votes = collections.defaultdict(collections.Counter)  # crib unit -> letter
        for t, (w, ys) in crib.items():
            for (r, s), y in zip(w, ys): votes["W" if r == "U" else r, s][D.idx(lm, y)] += len(occ[t])
        tt, rest, given, it = [], [], 0, iter(truth)
        for tpg, bpg in zip(tpages, bp):
            for j, tw in enumerate(tpg):
                ys, t = [next(it) for _ in tw], name(tw)
                if t in crib:
                    bpg[j] = tuple(("W" if r == "U" else r, s) for r, s in crib[t][0]); given += len(ys)
                same = [u[1] for u in tw] == [u[1] for u in bpg[j]]
                tt += ys if same else [None] * len(bpg[j]); rest += [t not in crib] * len(bpg[j])
        seq, nt = C.stream(bp)
        fixed = {v: votes[u].most_common(1)[0][0] for v, u in zip(seq, (u for pg in bp for w in pg for u in w)) if v >= 0 and u in votes}
        prev = [-1] * len(seq)
        s, K, Sh = S.solve(seq, prev, lm, rnd, False, None, fixed or None)
        assert all(K[v] == c for v, c in fixed.items())
        best = collections.defaultdict(collections.Counter)
        for t, y in zip(seq, tt):
            if t >= 0 and y is not None: best[t][D.idx(lm, y)] += 1
        T = [fixed.get(t, best[t].most_common(1)[0][0] if best[t] else K[t]) for t in range(len(K))]

        def hits(key, keep):
            return sum(1 for t, y, q in zip(seq, tt, keep) if q and t >= 0 and y is not None
                       and lm.al[key[t]].translate(O.NORM) == y.translate(O.NORM))

        every, n_rest = [True] * len(seq), len(truth) - given
        fs, ts = D.score_rust(seq, prev, lm, K, Sh), D.score_rust(seq, prev, lm, T, Sh)
        row = dict(kind="t533", section=L, seed=SEED, crib=k, order=getattr(lm, "order", 3), moves=moves, restarts=restarts,
                   noise=os.environ.get("VOYNICH_INIT_NOISE"), acc423=hits(K, every) / len(truth), acc_rest=hits(K, rest) / n_rest,
                   given=given / len(truth), ceiling423=hits(T, every) / len(truth), split_match=split_match,
                   oracle=X["oracle"], types=nt, fixed=len(fixed), solve_score=s, found=fs, true=ts,
                   limited="search" if ts[1] > fs[1] else "model",
                   text="".join(lm.al[K[v]] if v >= 0 else "." for v in seq[:400]), seconds=round(time.time() - start, 1))
        if hasattr(lm, "lpf"): os.unlink(lm.lpf)
        with open(out, "a") as f: f.write(json.dumps(row) + "\n")
        print(f"{L} k {k}: acc423 {row['acc423']:.3f} rest {row['acc_rest']:.3f} given {row['given']:.3f} "
              f"ceiling {row['ceiling423']:.3f} {row['seconds']}s", file=sys.stderr, flush=True)


if __name__ == "__main__":
    truth() if sys.argv[6] == "truth" else solve()
