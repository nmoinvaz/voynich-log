"""T436: why does the order-5 word-halves solver fail on some texts? Search or model?
T427 and T429 (order 5) failed on Naibbe seed 1 (.18-.19) and on the French, Spanish and Portuguese controls even with 32
restarts, while other texts read at 100%. For each case this reruns T423's job exactly (same seeds, so the same solve), then asks
the solver's score mode for the score of the key it found and of the true key (each unit type -> the plaintext letter it most
often stands for; unit types with no known truth keep the found letter). If the true key scores higher, the search missed it
(search-limited: more or slower search can fix it). If the found key scores at least as high, the model prefers a wrong
reading (model-limited: more search cannot fix it).
Rule, fixed before running: over the cases that fail (accuracy < .60), model-limited if >= 3 of 4 are, search-limited if >= 3 of 4
are, else mixed. Order-3 rows for the same cases are a reference.
acc423 is T423's own accuracy (Naibbe: hits over all letters; controls: hits over known units), for comparison with T429.
Cases: Naibbe mdl seeds 0, 1, 2; controls (layout B) Latin, Italian, French, Spanish, Portuguese, Croatian.
VOYNICH_ORDER sets the order; MOVES and RESTARTS are arguments.
Usage: t436_order5_diag.py REPO BIBLES WORK DL OUT.jsonl WORKERS MOVES RESTARTS"""
import collections, json, os, random, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t423_halves_solve as H  # noqa: E402

S, C, O = H.S, H.C, H.O
CASES = [("naibbe", k) for k in range(3)] + [("control", lg) for lg in ("Latin", "Italian", "French", "Spanish", "Portuguese", "Croatian")]


def score_rust(toks, prev, lm, K, Sh):
    head = f"score {lm.A} {S.LAMBDA!r} {S.MOVES} {S.RESTARTS} 1 0 {S.T0!r} {S.T1!r} {S.SRATE!r} {getattr(lm, 'order', 3)} {S.lpfile(lm)} {len(toks)}"
    groups = [[v] for v in range(max(toks) + 1)]; gs = " ".join(f"1 {g[0]}" for g in groups)
    body = " ".join([head, " ".join(map(repr, lm.freq)), " ".join(map(str, toks)), " ".join(map(str, prev)), str(len(groups)), gs,
                     " ".join(map(repr, lm.pf)), repr(S.GRATE), "0", str(len(K)), " ".join(map(str, K)), str(len(Sh)), " ".join(map(str, Sh))])
    out = subprocess.run([S.RUST], input=body, capture_output=True, text=True, check=True).stdout.split()
    return float(out[0]), float(out[1])


def idx(lm, c):
    if c in lm.al: return lm.al.index(c)
    c = c.translate(O.NORM); return lm.al.index(c) if c in lm.al else None


def case(spec):
    kind, x = spec; repo, bib, dl = H.ARGS; mx.setup(str(repo), str(dl))
    if kind == "naibbe":
        rnd = random.Random(f"{H.SEED}-mdl-{x}"); tpages, truth, _, _ = O.parse(repo)
        glyph_pages = [[tuple(H.G.findall("".join(u[1] for u in w))) for w in pg] for pg in tpages]
        bp = H.segment(glyph_pages, "mdl", rnd); lm = O.lm_from(H.bible_letters(bib, "Latin", "tail")); tt, it = [], iter(truth)
        for tpg, bpg in zip(tpages, bp):
            for tw, bw in zip(tpg, bpg):
                ys = [next(it) for _ in tw]; tt += ys if [u[1] for u in tw] == [u[1] for u in bw] else [None] * len(bw)
        seq, nt = C.stream(bp)
    else:
        rnd = random.Random(f"{H.SEED}-control-mdl-{x}-B"); lm = O.lm_from(H.bible_letters(bib, x, "tail"))
        cp = H.segment(C.layout_pages(repo, "B"), "mdl", random.Random(f"{H.SEED}-seg-B"))
        cp, tt = C.control(cp, H.bible_letters(bib, x, "head"), lm, rnd); seq, nt = C.stream(cp)
        C.shuffle_words(cp, rnd)  # T423's job draws its shuffled copy before the real solve; keeps the solve seeds equal
    prev = [-1] * len(seq); s, K, Sh = S.solve(seq, prev, lm, rnd, False)
    votes = collections.defaultdict(collections.Counter)
    for t, y in zip(seq, tt):
        if t >= 0 and y is not None and idx(lm, y) is not None: votes[t][idx(lm, y)] += 1
    T = [votes[t].most_common(1)[0][0] if votes[t] else K[t] for t in range(len(K))]
    acc = lambda key: sum(1 for t, y in zip(seq, tt) if t >= 0 and y is not None and lm.al[key[t]].translate(O.NORM) == y.translate(O.NORM)) / max(1, sum(1 for y in tt if y is not None))
    fs, ts = score_rust(seq, prev, lm, K, Sh), score_rust(seq, prev, lm, T, Sh)
    if kind == "naibbe": a423 = sum(1 for t, y in zip(seq, tt) if t >= 0 and y is not None and lm.al[K[t]].translate(O.NORM) == y.translate(O.NORM)) / len(truth)
    else: a423 = sum(1 for t, y in zip(seq, tt) if t >= 0 and lm.al[K[t]] == y) / max(1, sum(t >= 0 for t in seq))
    if hasattr(lm, "lpf"): os.unlink(lm.lpf)
    return dict(kind=kind, case=x, order=getattr(lm, "order", 3), moves=S.MOVES, restarts=S.RESTARTS, acc_found=acc(K), acc_true=acc(T), acc423=a423,
                solve_score=s, found=fs, true=ts, limited="search" if ts[1] > fs[1] else "model", types=nt)


def init(args, moves, restarts):
    H.init(args, moves, restarts); H.ARGS = args


if __name__ == "__main__":
    repo, bib, dl, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5])
    workers, S.MOVES, S.RESTARTS = int(sys.argv[6]), int(sys.argv[7]), int(sys.argv[8]); args = (repo, bib, dl)
    init(args, S.MOVES, S.RESTARTS); out.parent.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(workers, initializer=init, initargs=(args, S.MOVES, S.RESTARTS)) as ex, open(out, "w") as f:
        for r in ex.map(case, CASES):
            f.write(json.dumps(r) + "\n"); f.flush()
            print(f"{r['kind']} {r['case']} order {r['order']}: acc found {r['acc_found']:.3f} true {r['acc_true']:.3f}; score found {r['found'][1]:.5f} true {r['true'][1]:.5f} -> {r['limited']}", file=sys.stderr, flush=True)
    rs = [json.loads(l) for l in open(out)]; fail = [r for r in rs if r["acc_found"] < .60]; m = sum(r["limited"] == "model" for r in fail)
    v = "model-limited" if fail and m >= .75 * len(fail) else "search-limited" if fail and len(fail) - m >= .75 * len(fail) else "mixed" if fail else "no failures"
    print(f"failing cases {len(fail)}, model-limited {m}. Verdict: {v}")
