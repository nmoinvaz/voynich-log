"""T1770 post hoc, decides nothing: the T351 Arabic 200-merge control as the head/tail split moves.
The fixed reader leaves Arabic's joined letters unchanged and only moves this split.
Usage: t1770_posthoc.py REPO BIBLES WORK DL OUT.md   (env VOYNICH_ANNEAL set; one solve at a time)"""
import sys
from pathlib import Path

if __name__ == "__main__":
    repo, bib, dl, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5])
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import mx
    import t227_228
    import t346_decode as D
    import t351_chunk_solve as C
    from t1770_reader import fixed_bible_u

    mx.setup(str(repo), str(dl)); C.init((repo, bib, dl), C.S.MOVES, 8)
    readers = {"old": t227_228.bible_u, "fixed": fixed_bible_u}
    base = None
    md = ["## T1770 post hoc: the Arabic 200-merge control against the head/tail split\n",
          "Run after the scored values were seen. It decides nothing.\n",
          "| Reader | Split at word | Letters in the head | Letters recovered | Solvable (>= 60%) |", "|---|---:|---:|---:|---|"]
    runs = [("old", h) for h in (29000, 29500, 29900, 30000, 30100, 30500, 31000)] + [("fixed", 30000)]
    for name, hold in runs:
        D.bible_u, D.HOLD = readers[name], hold
        head = len(D.bible_letters(bib, "Arabic", "head"))
        r = C.job(("control", 200, "Arabic", "B"))
        md.append(f"| {name} | {hold:,} | {head:,} | {r['acc']:.1%} | {'yes' if r['acc'] >= C.SOLVABLE else 'no'} |")
        print(md[-1], file=sys.stderr, flush=True)
    outp.write_text("\n".join(md) + "\n", encoding="utf-8")
