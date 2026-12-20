"""T090: are line-final -m words short forms of attested mid-line -in/-iin words? Usage: t090_m_short.py REPO BIBLES WORK DL"""
import sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402

def long_forms(stem):
    s = stem.rstrip("ai") if stem.endswith(("a", "i")) else stem
    return {s + e for e in ("aiin", "ain", "iin", "in", "aiiin")}

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4])
    for L in "AB":
        mid = Counter(); fin = []
        for r in vx.lines():
            w = r["words"]
            if r["lang"] != L or len(w) < 3: continue
            mid.update(w[1:-1]); fin.append(w[-1])
        fm = [w for w in fin if w.endswith("m") and len(w) >= 2]
        hit = sum(1 for w in fm if long_forms(w[:-1]) & set(mid))
        base = [w for w, c in mid.items() for _ in range(c) if w[-1] in "lr" and len(w) >= 2]
        bh = sum(1 for w in base if long_forms(w[:-1]) & set(mid))
        ex = Counter(w for w in fm if long_forms(w[:-1]) & set(mid)).most_common(6)
        print(f"Voynich {L}: line-final -m tokens {len(fm)}, with an attested -in form {hit / len(fm):.0%}; "
              f"baseline (mid-line -l/-r, {len(base):,} tokens) {bh / len(base):.0%}; difference {100 * (hit / len(fm) - bh / len(base)):+.0f} pts")
        print("  examples: " + ", ".join(f"{w} ({c}) -> {'/'.join(sorted(f for f in long_forms(w[:-1]) if f in mid))}" for w, c in ex))
