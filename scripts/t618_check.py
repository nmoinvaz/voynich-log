"""T618 post-hoc, decides nothing: do the split moves split words under a mostly true key, and does the objective rank that state above the blind one?
T580 B, each mdl seed: the blind L solve again, then the same lattice with every unit that has a true letter pinned to it.
Usage (env as t618_solve.py): t618_check.py REPO BIBLES WORK DL OUTDIR"""
import collections, json, math, os, random, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import t618_solve as L  # noqa: E402

S, P, O = L.S, L.P, L.O


def objective(of, cands, choice, seq, words, K, lm):
    """LM - sum m ln(m / (M q)) + sum n ln(n / M), as the lattice anneal scores a state."""
    end, ids = L.final(of, cands, choice, seq, words)
    windows = sum(all(t >= 0 for t in ids[i - lm.order + 1:i + 1]) for i in range(lm.order - 1, len(ids)))
    n = collections.Counter(t for t in ids if t >= 0); m = collections.Counter()
    for t, c in n.items(): m[K[t]] += c
    M = sum(n.values())
    return (L.recompute(ids, K, lm) * windows - sum(v * math.log(v / (M * max(lm.freq[c], 1e-6))) for c, v in m.items())
            + sum(v * math.log(v / M) for v in n.values()))


def job(seed):
    repo, bib, dl = L.H.ARGS; mx.setup(str(repo), str(dl))
    tw, truth, gwords, words, flags, seq, tid = L.prepare("t580", "L", seed)
    lm = O.lm_from(L.bible_letters(bib, "Latin", "tail"))
    of, cands = L.lattice(gwords, words, seq, tid, True)
    votes, it = collections.defaultdict(collections.Counter), iter(truth)
    for w in tw:
        ys = [next(it).translate(O.NORM) for _ in w]
        if len(w) != 2: w, ys = [("", "".join(u[1] for u in w))], ys[:1] if len(w) == 1 else []
        for role, u, y in zip("PS" if len(w) == 2 else "W", w, ys): votes[role, u[1]][y] += 1  # truth's role names differ from mdl's
    ix = {}
    for i, c in enumerate(lm.al): ix.setdefault(c.translate(O.NORM), i)
    pinned = {i: ix[votes[u].most_common(1)[0][0]] for u, i in tid.items() if u in votes}
    rows = []
    for name, restarts, fixed in (("blind, as arm L", 128, None), ("units with a true letter pinned", 4, pinned)):
        S.RESTARTS = restarts
        L.Tap.tail, L.Tap.seen = L.tail(of, cands), []; S.subprocess = L.Tap
        S.solve(seq, [-1] * len(seq), lm, random.Random(f"587-t580-mdl-{seed}"), False, None, fixed)
        lines = L.Tap.seen[0][1].split("\n"); K = [int(x) for x in lines[1].split()]; choice = [int(x) for x in lines[3].split()]
        end, ids = L.final(of, cands, choice, seq, words)
        got = P.score(end, tw, truth, {u: K[i] for u, i in tid.items()}, ids, lm)
        split = sum(P.strings(a) == P.strings(b) for a, b in zip(end, tw)) / len(tw)
        rows.append(dict(seed=seed, state=name, restarts=restarts, pinned=len(fixed or {}), keyed=len(tid), acc=got["acc_all"], split_match=split, units=len(ids),
                         whole_to_two=sum(len(words[t]) == 1 and len(end[t]) == 2 for t in range(len(tw))), words=len(tw), score=float(lines[0]),
                         objective=objective(of, cands, choice, seq, words, K, lm)))
    os.unlink(lm.lpf)
    return rows


if __name__ == "__main__":
    repo, bib, dl, od = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]).resolve()
    with ProcessPoolExecutor(3, initializer=L.H.init, initargs=((repo, bib, dl), 1000000, 128)) as ex:
        rows = [r for rs in ex.map(job, L.SEEDS) for r in rs]
    for r in rows: print(r)
    (od / "posthoc.json").write_text(json.dumps(rows, indent=1) + "\n")
