"""T061: adjacent exact repeats by frequency band, top repeaters, line-edge share. Usage: t061_repeat_sources.py REPO BIBLES WORK DL"""
import sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402

def reps(pgs):
    return Counter(p[i] for p in pgs for i in range(len(p) - 1) if p[i] == p[i + 1])

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4])
    for L in "AB":
        pgs = vx.voynich_pages(L); freq = Counter(w for p in pgs for w in p); real = reps(pgs)
        sh = Counter()
        for s in range(20): sh.update(reps(vx.shuffle_within(pgs, s)))
        bands = [(1, 4), (5, 19), (20, 99), (100, 10 ** 9)]
        print(f"\n**Voynich {L}** ({sum(real.values())} adjacent repeats, {sum(sh.values()) / 20:.1f} expected)\n")
        print("| Word frequency | Observed | Expected after shuffle | Ratio |\n|---|---:|---:|---:|")
        for lo, hi in bands:
            o = sum(v for w, v in real.items() if lo <= freq[w] <= hi); e = sum(v for w, v in sh.items() if lo <= freq[w] <= hi) / 20
            print(f"| {lo}-{hi if hi < 10 ** 9 else 'max'} | {o} | {e:.1f} | {o / e if e else float('nan'):.2f} |")
        print("\nTop repeaters: " + ", ".join(f"{w} {c} (exp {sh[w] / 20:.1f})" for w, c in real.most_common(8)))
        edge = tot = 0
        for r in vx.lines():
            if r["lang"] != L: continue
            ws = r["words"]
            for i in range(len(ws) - 1):
                if ws[i] == ws[i + 1]:
                    tot += 1; edge += i == 0 or i + 1 == len(ws) - 1
        print(f"Within-line repeats touching the first or last word: {edge}/{tot}")
