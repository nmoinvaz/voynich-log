"""T050: A vs B network spectra with passage-matched pairs (all pairs compare different passages).
Usage: t050_ab_spectra_matched.py REPO BIBLES WORK DL"""
import itertools, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import repeat_screen as rs, slot_types as st  # noqa: E401,E402
from t044_ab_spectra import N, spectrum, dist  # noqa: E402

if __name__ == "__main__":
    vy = rs.voynich_by_language()
    langs = ["Latin", "Italian", "Finnish", "German", "Vietnamese"]
    S = {}
    for n in langs:
        w = ["".join(x) for x in st.bible(n)]
        S[n] = (spectrum(w[:N]), spectrum(w[30000:30000 + N]))
    S["Voynich A"] = (spectrum(vy["A"][:N]), spectrum(vy["A"][N:2 * N]))
    S["Voynich B"] = (spectrum(vy["B"][:N]), spectrum(vy["B"][-N:]))
    same = {n: dist(*S[n]) for n in S}
    cross = {f"{a} / {b}": (dist(S[a][0], S[b][1]) + dist(S[a][1], S[b][0])) / 2 for a, b in itertools.combinations(langs, 2)}
    ab = (dist(S["Voynich A"][0], S["Voynich B"][1]) + dist(S["Voynich A"][1], S["Voynich B"][0])) / 2
    print("| Pair (different passages) | Spectral distance |\n|---|---:|")
    for k, v in same.items(): print(f"| {k}, same language | {v:.4f} |")
    for k, v in sorted(cross.items(), key=lambda x: x[1]): print(f"| {k} | {v:.4f} |")
    print(f"| Voynich A / B | {ab:.4f} |")
    ok = max(same[n] for n in langs) < min(cross.values())
    print(f"control: {'PASS' if ok else 'FAIL'} (same-language max {max(same[n] for n in langs):.4f}, cross min {min(cross.values()):.4f})")
    if ok:
        print(f"verdict: {'same language' if ab <= max(same.values()) and ab < min(cross.values()) else 'not shown'}")
