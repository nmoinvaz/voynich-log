"""T069: Naibbe ciphertexts at several short-range reuse rates: edge MI excess, stream rho, local reuse.
Usage: t069_naibbe_sr.py REPO BIBLES WORK DL (reads ../results/naibbe/sr_*.txt)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t068_naibbe import traits  # noqa: E402

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); d = Path(__file__).resolve().parent.parent / "results/naibbe"
    print("| Short-range reuse rate | Groups | Edge MI excess | Stream rho | Neighbor-relative excess |\n|---:|---:|---:|---:|---:|")
    for r in ("0.004", "0.02", "0.05", "0.10"):
        ls = [l.split() for l in open(d / f"sr_{r}.txt") if l.split()]
        e, rho, rel = traits(ls); print(f"| {r} | {sum(map(len, ls)):,} | {e:+.3f} | {rho:+.2f} | {rel:+.1%} |")
