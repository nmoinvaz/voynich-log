"""T603 exploratory: why the reader fell under 99%. No text is scored against the Voynich.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t603_reader.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import json, multiprocessing, os, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t603_sheet_spelling as R  # noqa: E402

V, U, F, T = R.V, R.U, R.F, R.T
LOG, GOT = [], {}


def run(job):
    c, L, seed = job
    LOG.clear()
    X, info = R.generate(L, seed, c)
    out = {"c": c, "L": L, "seed": seed, "recovered": info["recovered"]}
    if c:
        got, truth = GOT["last"]
        units = iter(LOG)
        n = {True: 0, False: 0}; wrong = {True: 0, False: 0}
        for g, t in zip(got, truth):  # one entry per written word; run-together words hold several units
            text, reused = "", False
            while len(text) < len(t):
                u, used = next(units); text += u; reused |= used > 0
            assert text == t
            n[reused] += 1; wrong[reused] += g != t
        out.update(words_reused=n[True], wrong_reused=wrong[True], words_usual=n[False], wrong_usual=wrong[False])
    return out


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    V.setup(); R.hook(); F.place = T.place
    OUT = U.OUT
    T.WORDS.extend(T.cut_words())
    share, append = F.share_right, R.Page.append

    def kept(got, truth):
        GOT["last"] = got, truth
        return share(got, truth)

    def noted(self, x):
        if R.REUSE["c"]: LOG.append((R.REUSE["pending"][0], R.REUSE["pending"][2]))
        append(self, x)

    F.share_right, R.Page.append = kept, noted
    jobs = [(c, L, i) for c in (0, .75) for L in "BA" for i in R.SEEDS]
    with multiprocessing.get_context("fork").Pool(2) as pool:
        rows = pool.map(run, jobs, 1)
    (OUT / "reader.json").write_text(json.dumps(rows, indent=1) + "\n")
    for r in rows: print(r, flush=True)
