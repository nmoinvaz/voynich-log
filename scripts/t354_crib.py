"""T354: how big a crib unlocks a letter-pair code? The true letter pairs of the k commonest word types of one control are given
to the solver and never moved; accuracy is measured on the other word types only.
Usage (VOYNICH_ANNEAL must point at the Rust solver): t354_crib.py REPO BIBLES WORK DL OUT.md WORKERS MOVES ORDER DESIGN LANG K1,K2,..."""
import json, random, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t347_design_sweep as S  # noqa: E402
import t353_restarts as R  # noqa: E402


def init(args, moves, restarts):
    R.init(args, moves, restarts)


def one(k):
    lm, seq, prev, groups, truth = R.PROB; ix = {c: i for i, c in enumerate(lm.al)}; true = {}
    for v, c in zip(seq, truth):
        if v >= 0: true[v] = ix[c]
    fixed = {v: true[v] for v in true if v // 2 < k}
    s, K, _ = S.solve_rust(seq, prev, lm, random.Random(k), False, groups, fixed)
    pairs = [(K[v], ix[c]) for v, c in zip(seq, truth) if v >= 0 and v not in fixed]
    return dict(k=k, score=s, acc=sum(a == b for a, b in pairs) / max(len(pairs), 1), given=sum(1 for v in seq if v in fixed) / len(seq),
                text="".join(lm.al[K[v]] if v >= 0 else "." for v in seq[:60]))


if __name__ == "__main__":
    a = sys.argv; repo, bib, dl, outp = Path(a[1]).resolve(), Path(a[2]).resolve(), Path(a[4]).resolve(), Path(a[5])
    workers, S.MOVES, order, design, lang, ks = int(a[6]), int(a[7]), int(a[8]), a[9], a[10], [int(x) for x in a[11].split(",")]; S.RESTARTS = 2
    S.ORDER = order; assert S.RUST, "set VOYNICH_ANNEAL"
    with ProcessPoolExecutor(workers, initializer=init, initargs=((repo, bib, dl, design, lang, order), S.MOVES, S.RESTARTS)) as ex:
        rows = list(ex.map(one, ks))
    md = [f"## T354: crib size for one {design} {lang} control (order {order}, {S.MOVES:,} moves x {S.RESTARTS} restarts)\n",
          "| Crib: commonest word types given | Letters given | Letters right among the rest | Score per letter | Decoded start |", "|---:|---:|---:|---:|---|"]
    md += [f"| {r['k']} | {r['given']:.1%} | {r['acc']:.3f} | {r['score']:.4f} | `{r['text']}` |" for r in rows]
    outp.write_text("\n".join(md) + "\n"); outp.with_suffix(".jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows)); print("\n".join(md))
