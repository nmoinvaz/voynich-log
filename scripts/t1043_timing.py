"""Time J.z on T380's Voynich break pairs. Prints sizes and seconds only, no z. Usage: t1043_timing.py REPO BIBLES WORK DL TRANSCRIPTION (T380's imports read argv 1-4)"""
import random, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t328_gap_junction as J  # noqa: E402

J.NPERM = 200
sel = [p for p in J.pairs(J.lines(Path(sys.argv[1]) / sys.argv[5])) if p[0] == "break"]
r = random.Random(0); t = time.time()
for _ in range(5): J.z(sel, r)
s = (time.time() - t) / 5
print(f"break pairs {len(sel)}, seconds per J.z {s:.3f}, upper bound for 1616 calls per transcription {1616 * s / 60:.1f} min")
