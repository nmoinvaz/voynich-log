"""T353: does brute force find a letter-pair key? One control (a Bible text enciphered with each Voynich-like word standing for a
letter pair) is solved from many independent random starts; each start reports its score and its share of letters right.
If the best-scoring start is right, more restarts are the way to read pair codes; if no start comes near, the search must change.
Usage (VOYNICH_ANNEAL must point at the Rust solver):
  t353_restarts.py REPO BIBLES WORK DL OUT.md WORKERS STARTS MOVES ORDER DESIGN LANG"""
import collections, json, os, random, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t347_design_sweep as S  # noqa: E402
from scorecard import structure  # noqa: E402
from t346_decode import LM, bible_letters  # noqa: E402

PROB = None


def setup(repo, bib, dl, design, lang, order):
    mx.setup(str(repo), str(dl)); text = bible_letters(bib, lang, "tail"); lm = S.NLM(text, order) if order > 3 else LM(text)
    pc = collections.Counter(zip(text, text[1:])); lm.pf = [pc[(x, y)] for x in lm.al for y in lm.al]
    V = structure("B"); n = sum(1 for pg in V for para in pg for ln in para for w in ln); w = S.width(design)
    pages, truth = S.cipher(design, lm, bible_letters(bib, lang, "head")[:n * w], V, random.Random(f"{S.SEED}-control-{design}-{lang}-B"))
    tk, pv, _ = S.encode_stream(pages, design); seq, prev, nt = S.ids(tk, pv); groups = None
    if w == 2: seq, prev, groups = [t * 2 + j if t >= 0 else -1 for t in seq for j in (0, 1)], [-1] * (2 * len(seq)), [[2 * t, 2 * t + 1] for t in range(nt)]
    return lm, seq, prev, groups, truth


def init(args, moves, restarts):
    global PROB
    S.MOVES, S.RESTARTS = moves, restarts  # spawned workers re-import S and would otherwise keep its defaults
    PROB = setup(*args)


def one(seed):
    lm, seq, prev, groups, truth = PROB; s, K, _ = S.solve_rust(seq, prev, lm, random.Random(seed), False, groups)
    L = [K[t] if t >= 0 else -1 for t in seq]; acc = sum(1 for x, y in zip(L, truth) if x >= 0 and lm.al[x] == y) / max(sum(x >= 0 for x in L), 1)
    return dict(seed=seed, score=s, acc=acc, text="".join(lm.al[x] if x >= 0 else "." for x in L[:60]))


if __name__ == "__main__":
    a = sys.argv; repo, bib, dl, outp = Path(a[1]).resolve(), Path(a[2]).resolve(), Path(a[4]).resolve(), Path(a[5])
    workers, starts, S.MOVES, order, design, lang = int(a[6]), int(a[7]), int(a[8]), int(a[9]), a[10], a[11]; S.RESTARTS = 1; S.ORDER = order
    assert S.RUST, "set VOYNICH_ANNEAL"
    jl = outp.with_suffix(".jsonl"); done = [json.loads(l) for l in jl.read_text().splitlines()] if jl.exists() else []
    todo = [k for k in range(starts) if k not in {r["seed"] for r in done}]
    with ProcessPoolExecutor(workers, initializer=init, initargs=((repo, bib, dl, design, lang, order), S.MOVES, S.RESTARTS)) as ex, open(jl, "a") as f:
        for r in ex.map(one, todo):
            f.write(json.dumps(r) + "\n"); f.flush(); done.append(r); print(f"start {r['seed']}: score {r['score']:.4f} acc {r['acc']:.3f}", file=sys.stderr, flush=True)
    done.sort(key=lambda r: -r["score"]); accs = sorted(r["acc"] for r in done)
    md = [f"## T353: {len(done)} independent starts on one {design} {lang} control (order {order}, {S.MOVES:,} moves each)\n",
          "| Rank by score | Score per letter | Letters right | Decoded start |", "|---:|---:|---:|---|"]
    md += [f"| {i + 1} | {r['score']:.4f} | {r['acc']:.3f} | `{r['text']}` |" for i, r in enumerate(done[:10])]
    md += ["", f"- Letters right over all starts: min {accs[0]:.3f}, median {accs[len(accs) // 2]:.3f}, max {accs[-1]:.3f}; starts >= 0.6: {sum(x >= .6 for x in accs)}.",
           f"- Best-scoring start: {done[0]['acc']:.3f} letters right. " + ("Brute force reads it: the best score picks a correct key." if done[0]["acc"] >= .6 else
           "Brute force does not read it at this budget: the search must change." if accs[-1] < .3 else "Some starts come near; the best score does not pick them all.")]
    outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
