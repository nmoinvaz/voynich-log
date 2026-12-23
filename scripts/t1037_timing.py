"""Times one small step of each heavy T385 loop. Prints seconds only, no statistic.
Usage: t1037_timing.py REPO BIBLES WORK DL"""
import random, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t385_a_lists as A  # noqa: E402
import t385_common as C  # noqa: E402
import t385_b_jars as B  # noqa: E402
import t385_c_codenames as CC  # noqa: E402
import t385_cp_codenames as CP  # noqa: E402


def timed(label, fn, scale):
    t = time.perf_counter(); fn(); d = time.perf_counter() - t
    print(f"{label}: step {d:.3f} s, x{scale} = {d * scale:.0f} s")
    return d * scale


if __name__ == "__main__":
    repo, dl = Path(sys.argv[1]).resolve(), Path(sys.argv[4]).resolve()
    P = C.paragraphs(C.path_of(repo, "ZL")); SB, HB = A.sect(P, "S", "B"), A.sect(P, "H", "B"); r = random.Random(0)
    total = 0
    total += timed("a1 10 shuffles on S-B (7 texts x 2 transcriptions x 500)", lambda: A.a1(SB, r, nnull=10), 7 * 2 * 50)
    ts = A.itoks(SB); n = len(A.itoks(HB))
    total += timed("a2 one 500-shuffle dependence draw (4 cases x 2 transcriptions x 501)", lambda: A.dependence(r.sample(ts, n), r), 4 * 2 * 501)
    lab = {w for pg, sec, lg, t, w in C.labels(C.path_of(repo, "ZL")) if sec == "P"}
    rest = [p for p in P if not ((p["sec"] in "SH" and p["lang"] == "B") or p["sec"] == "P")]
    total += timed("b one evaluate row (about 34 rows over b, b', bx)", lambda: B.evaluate(SB, HB, rest, lab, set(B.toks(P)), r), 34)
    CC.T.mx.setup(str(repo), str(dl))
    Q = CC.T.build(CC.T.zl_lines(repo), "B", CC.T.headers(repo)); ts2 = CC.tokshare_of(Q); pages = list(ts2)
    hi, lo = [r.choice(pages) for _ in range(600)], [r.choice(pages) for _ in range(1500)]
    total += timed("c 100 null draws (3 texts x 2 transcriptions x 2000)", lambda: [CC.delta(hi, lo, ts2, r, CC.NSUBP) for _ in range(100)], 3 * 2 * 20)
    items = [(r.choice(pages), r.randrange(10)) for _ in range(3000)]
    total += timed("c' 20 class deltas (3 texts x 2 transcriptions x 2000)", lambda: [CP.class_delta(items, ts2, r, CP.NSUBP) for _ in range(20)], 3 * 2 * 100)
    print(f"sum: {total:.0f} s")
