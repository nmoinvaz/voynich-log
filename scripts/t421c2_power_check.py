"""T421c2 (exploratory, written after T421c): how close to the 80% bar is T421c's B power, measured with more draws?
T421c's IT2a B positive control reached z >= 2 in 39 of 50 draws (78%, bar 80%); ZL B in 84%. With 50 draws the share has an SE of
about .06, so the pass or fail is within the control's own noise. This reruns both B cells' controls with 200 draws at the same
calibrated share s (.15) and the same negative. It does not change T421c's verdict.
Usage: t421c2_power_check.py REPO BIBLES WORK DL OUT.md"""
import random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
import t421c_stroke_halves as C  # noqa: E402
from t282_sheets import load  # noqa: E402
from t328_gap_junction import lines  # noqa: E402

N, S = 200, .15

if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); r = random.Random(42132)
    words, info, order, pos = load(repo)
    md = ["## T421c2 (exploratory): T421c's B power with 200 draws\n", f"Same design as T421c's controls, s = {S}, {N} draws, null {C.NCPERM} permutations per draw.\n",
          "| Transcription | Negative: share z < 2 (95% CI) | Positive: share z >= 2 (95% CI) | Positive mean z |", "|---|---|---|---:|"]
    for k, f in C.FILES.items():
        S_ = [l for l in lines(repo / f) if l[0] == "B"]; Te, Ti = C.half_tokens(S_, "e"), C.half_tokens(S_, "i")
        st = C.strata(info, {t[0] for t in Te} | {t[0] for t in Ti}); neg, posz = [], []
        for _ in range(N):
            neg.append(C.xz(Te, C.negative(Ti, st, r), st, r, C.NCPERM)[0])
            Pe, Pi = C.planted(Te, Ti, st, S, r); posz.append(C.xz(Pe, Pi, st, r, C.NCPERM)[0])
        a, b = sum(x < C.BAR for x in neg) / N, sum(x >= C.BAR for x in posz) / N
        ci = lambda p: f"{p:.2f} ({max(0, p - 1.96 * (p * (1 - p) / N) ** .5):.2f}-{min(1, p + 1.96 * (p * (1 - p) / N) ** .5):.2f})"
        md.append(f"| {k} | {ci(a)} | {ci(b)} | {statistics.mean(posz):+.2f} |"); print(k, a, b, file=sys.stderr, flush=True)
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
