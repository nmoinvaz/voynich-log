"""T1807, after the results: what each blind state reads, and how much of the cipher's plaintext the letter model's
training text holds. Decides nothing. Writes results/t1807/check.json.

Usage (env as scripts/t1807_env.sh): t1807_check.py REPO BIBLES WORK DL OUTDIR"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import t1807_run as T  # noqa: E402

R, S, P, O, H, L = T.R, T.S, T.P, T.O, T.H, T.L
NGRAM = 30


def main(od):
    repo, bib, dl = H.ARGS
    rows = []
    for name in T.NAMES:
        for seed in T.SEEDS:
            r = T.read(od, ("blind", name, seed))
            lm, tw, truth, words, seq, tid, of, cands = T.cell("blind", seed)
            end, ids = L.final(of, cands, r["choice"], seq, words)
            read = "".join(lm.al[r["K"][i]] if i >= 0 else "." for i in ids)
            T.drop(lm)
            rows.append(dict(name=name, seed=seed, first=read[:120]))
    plain = "".join(c.translate(O.NORM) for c in truth)
    model = "".join(c.translate(O.NORM) for c in R.bible_letters(bib, "Latin", "tail"))
    grams = {model[i:i + NGRAM] for i in range(len(model) - NGRAM + 1)}
    starts = range(0, len(plain) - NGRAM + 1)
    shared = sum(plain[i:i + NGRAM] in grams for i in starts) / len(starts)
    out = dict(plain_first=plain[:120], plain_letters=len(plain), model_letters=len(model), ngram=NGRAM,
               plain_ngrams_in_model=shared, readings=rows)
    (od / "check.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    a = sys.argv[1:]
    repo, bib, dl, od = (Path(a[i]).resolve() for i in (0, 1, 3, 4))
    H.ARGS = O.ARGS = (repo, bib, dl)
    mx.setup(str(repo), str(dl))
    main(od)
