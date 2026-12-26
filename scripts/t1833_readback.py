"""Words the reader misses, split by whether their true letters are among their possible readings.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t1833_readback.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import functools, json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1833_scribe as Z  # noqa: E402

M, R, F, SEEDS = Z.M, Z.R, Z.F, Z.SEEDS


def possible(tok, unit):
    """Whether the letters are the readings of the word cut into one or more pieces."""
    want = unit.translate(F.NORM)

    @functools.lru_cache(maxsize=None)
    def fits(i, at):
        if i == len(tok): return at == len(want)
        return any(want.startswith(a := x[0].translate(F.NORM), at) and fits(j, at + len(a))
                   for j in range(i + 1, len(tok) + 1) for x in R.candidates(tok[i:j])[0])

    return fits(0, 0)


def count(arm, L, seed, order):
    T_, truth, ds, *_ = Z.generate(L, seed, groups=None if arm == "t535" else Z.parse(order), shift=arm == "b")
    words = missed = impossible = j = 0
    for p, pg in enumerate(T_):
        desk = ds[M.QUIRES[L][p]]
        for para in pg:
            for i, ln in enumerate(para):
                Z.turned(desk, i % len(Z.parse(order)) if arm == "b" else 0).use()
                line = ln if arm == "t535" else Z.headless(ln, i)
                for tok, got in zip(line, R.read_line(line, M.FRAC, F.Q[L])):
                    words += 1
                    if got.translate(F.NORM) != truth[j].translate(F.NORM):
                        missed += 1
                        impossible += not possible(tok, truth[j])
                    j += 1
    assert j == len(truth)
    return words, missed, impossible


if __name__ == "__main__":
    Z.setup()
    out = Path(sys.argv[5])
    order = json.loads((out / "fit.json").read_text())["chosen"]
    md = ["## T1833 words the reader misses, seeds 700 to 704", "",
          "Arm (b) is read with the line-state reader.", "",
          "| Arm | Currier | Words | Missed | Missed with the true letters not a possible reading |",
          "|---|---|---:|---:|---:|"]
    for arm in Z.ARMS:
        for L in "BA":
            n = [sum(x) for x in zip(*(count(arm, L, s, order) for s in SEEDS))]
            md.append(f"| {arm} | {L} | {n[0]:,} | {n[1]:,} ({n[1] / n[0]:.2%}) | {n[2]:,} |")
            print(md[-1], flush=True)
    (out / "readback.md").write_text("\n".join(md) + "\n")
