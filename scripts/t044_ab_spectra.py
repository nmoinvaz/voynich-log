"""T044: compare word-similarity network spectra of Voynich A and B with same- and cross-language pairs.
Usage: t044_ab_spectra.py REPO BIBLES WORK DL"""
import itertools, sys
from collections import Counter
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import repeat_screen as rs, slot_types as st  # noqa: E401,E402

N, TOK, TOP, CTX, WIN = 5500, 5500, 100, 1000, 3

def spectrum(words):
    words = words[:TOK]; c = Counter(words)
    top = [w for w, _ in c.most_common(TOP)]; ctx = [w for w, _ in c.most_common(CTX)]
    ti = {w: i for i, w in enumerate(top)}; ci = {w: i for i, w in enumerate(ctx)}
    M = np.zeros((TOP, CTX))
    for i, w in enumerate(words):
        if w not in ti: continue
        for j in range(max(0, i - WIN), min(len(words), i + WIN + 1)):
            if j != i and words[j] in ci: M[ti[w], ci[words[j]]] += 1
    tot = M.sum(); pr = M.sum(1, keepdims=True) / tot; pc = M.sum(0, keepdims=True) / tot
    with np.errstate(divide="ignore", invalid="ignore"):
        P = np.maximum(np.log((M / tot) / (pr * pc)), 0); P[~np.isfinite(P)] = 0
    P /= np.linalg.norm(P, axis=1, keepdims=True) + 1e-12
    ev = np.sort(np.linalg.eigvalsh(P @ P.T))[::-1]
    return ev / ev.sum()

def dist(a, b):
    return float(np.linalg.norm(a - b))

if __name__ == "__main__":
    vy = rs.voynich_by_language()
    texts = {n: ["".join(w) for w in st.bible(n)] for n in ("Latin", "Italian", "Finnish", "German", "Vietnamese")}
    S = {}
    for n, w in texts.items():
        S[f"{n} 1"] = spectrum(w[:N]); S[f"{n} 2"] = spectrum(w[30000:30000 + N])
    S["Voynich A 1"] = spectrum(vy["A"][:N]); S["Voynich A 2"] = spectrum(vy["A"][N:2 * N])
    S["Voynich B 1"] = spectrum(vy["B"][:N]); S["Voynich B 2"] = spectrum(vy["B"][-N:])
    same = {n: dist(S[f"{n} 1"], S[f"{n} 2"]) for n in ("Latin", "Italian", "Finnish", "German", "Vietnamese", "Voynich A", "Voynich B")}
    langs = ["Latin", "Italian", "Finnish", "German", "Vietnamese"]
    cross = {f"{a}-{b}": dist(S[f"{a} 1"], S[f"{b} 1"]) for a, b in itertools.combinations(langs, 2)}
    ab = [dist(S[f"Voynich A {i}"], S[f"Voynich B {j}"]) for i in (1, 2) for j in (1, 2)]
    print("| Pair | Spectral distance |\n|---|---:|")
    for k, v in same.items(): print(f"| {k} half vs half (same language) | {v:.4f} |")
    for k, v in sorted(cross.items(), key=lambda x: x[1]): print(f"| {k} (different languages) | {v:.4f} |")
    print(f"| Voynich A vs B (4 sample pairs, mean) | {sum(ab) / 4:.4f} (range {min(ab):.4f}-{max(ab):.4f}) |")
    ctrl_ok = max(same[n] for n in ("Latin", "Italian", "Finnish")) < min(cross.values())
    hi_same = max(same.values())
    print(f"control (same-language halves all closer than every cross pair): {'PASS' if ctrl_ok else 'FAIL'}")
    if ctrl_ok:
        v = sum(ab) / 4
        print(f"verdict: A vs B {v:.4f}; same-language max {hi_same:.4f}; cross min {min(cross.values()):.4f} -> "
              f"{'same language' if v <= hi_same and v < min(cross.values()) else 'not shown to be the same language'}")
