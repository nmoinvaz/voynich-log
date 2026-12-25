"""T844 diagnostic: the share of tokens whose true split is among the lattice candidates.

Post-run only, decided by the coordinator; computed with the truth but never fed to
the method. For each cipher and seed it rebuilds the same mdl segmentation, fit
stream and lattice the solver uses, then asks whether the cipher's actual split of
each word is one of the splits that word type was offered. A token whose true
split is not offered can never split right, so it can never add a positive
letter-accuracy count; the share is a hard ceiling, not a reachable one.

Usage: t844_diag.py REPO BIBLES WORK DL OUTDIR TEXT
"""
import collections, json, random, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import t587_adapter as A  # noqa: E402
import t618_solve as L  # noqa: E402

P, H = L.P, L.H


def load(text, repo):
    if text == "t580_pliny":
        return A.convert(A.read(Path(repo) / "results/t814/units/t580_pliny_B.jsonl"))
    return P.load_text(text, repo)


def coverage(text, repo, seeds=(0, 1, 2)):
    tpages, _ = load(text, repo)
    tw = [w for pg in tpages for w in pg]
    gwords = P.glyph_words(tpages)
    rows = []
    for seed in seeds:
        main = H.seg_mdl(collections.Counter(gwords), random.Random(f"587-{text}-seg-mdl-{seed}"))
        words = [main[g] for g in gwords]
        seq, tid = P.fit_stream("", words, [True] * len(gwords))
        of, cands = L.lattice(gwords, words, seq, tid, True)
        offer = [set() for _ in cands]
        for w, cs in enumerate(cands):
            for o, _ in cs:
                offer[w].add(tuple(u[1] for u in o))
        covered = sum(tuple(u[1] for u in tw[i]) in offer[of[i]] for i in range(len(tw)))
        rows.append(dict(text=text, seed=seed, words=len(tw), covered=covered, share=covered / len(tw),
                         types=len(cands), types_with_alternatives=sum(len(c) > 1 for c in cands)))
    return rows


if __name__ == "__main__":
    repo, bib, dl, od, text = (Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(),
                               Path(sys.argv[4]).resolve(), Path(sys.argv[5]).resolve(), sys.argv[6])
    H.ARGS = (repo, bib, dl); L.O.ARGS = H.ARGS; od.mkdir(parents=True, exist_ok=True); mx.setup(str(repo), str(dl))
    rows = coverage(text, repo)
    for r in rows:
        print(r, flush=True)
    (od / f"diag_{text}.json").write_text(json.dumps(rows, indent=1) + "\n")