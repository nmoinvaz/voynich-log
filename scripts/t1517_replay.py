"""After the recount: replay T176's own function, score the blind pass, and vary the draw seeds.
Usage: t1517_replay.py REPO DL ZL3b-n.txt OUTDIR (REPO is the voynich-research checkout)"""
import contextlib, io, sys
from pathlib import Path

here = Path(__file__).parent
sys.path.insert(0, str(here))
import t1517_recount as rc
import t170_176 as target, vx

def main():
    repo, dl, zl, out = Path(sys.argv[1]), sys.argv[2], sys.argv[3], Path(sys.argv[4])
    vx.setup(repo, dl)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        res = target.t176(repo)
    text = buf.getvalue() + str(res) + "\n"
    (out / "replay.txt").write_text(text)
    report = (here.parent / "results/t170_176.md").read_text()
    lines = [l for l in text.splitlines() if l.strip()]
    print("replay lines found in the report:", sum(l in report for l in lines), "of", len(lines))

    # exploratory: the recount with 200 other seed blocks
    groups = rc.load(zl, rc.BASE)
    keys = [("A", "1"), ("B", "2"), ("B", "3")]
    n = 8970
    for how, blocks in (("subset", 200), ("choices", 50)):
        sep, gaps = 0, []
        for b in range(blocks):
            s = {}
            for g in keys[1:]:
                v = [rc.excess(groups[g], n, rc.random.Random(100000 + 40 * b + d), how) for d in range(40)]
                s[g] = rc.summary(v, "rank")
            gap = s[keys[1]][1] - s[keys[2]][2]
            gaps.append(gap)
            sep += gap > 0
        print(how, "B ranges separate in", sep, "of", blocks, "seed blocks; gap %.4f to %.4f" % (min(gaps), max(gaps)))

main()
