"""T053: spectral distance of consecutive 2,500-word chunks: Voynich sections vs Timm vs long Bible books.
Usage: t053_chunks.py REPO BIBLES WORK DL"""
import re, statistics as stt, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import chant_match as cm, song_check as sc  # noqa: E401,E402
import t044_ab_spectra as sp, t051_uniformity as un  # noqa: E401,E402

N = 2500

def chunk_d(words):
    ch = [words[i:i + N] for i in range(0, len(words) - N + 1, N)]
    sps = [sp.spectrum(c) for c in ch]
    return [sp.dist(a, b) for a, b in zip(sps, sps[1:])]

if __name__ == "__main__":
    repo = Path(sys.argv[1])
    un.BOOKS[:] = ["GEN", "PSA", "ISA", "JER", "EZK"]; un.N = 1
    sec = defaultdict(list)
    for loc, ws in cm.voynich_lines(repo / "voynich_20261028/data/ZL3b-n.txt"):
        n = int(re.match(r"f(\d+)", loc)[1])
        if 75 <= n <= 84: sec["Bathing B"] += ["".join(w) for w in ws]
        if n >= 103: sec["Stars B"] += ["".join(w) for w in ws]
    sec["Timm generator"] = ["".join(sc.TOK.findall(w)) for l in open(repo / "voynich_phase6/data/timm_generated_text.txt")
                             if not l.startswith("#") for w in l.split()]
    rows = {k: chunk_d(v) for k, v in sec.items()}
    for L in ("Latin", "Italian", "Vietnamese"):
        for b, w in un.books(L).items():
            if len(w) >= 3 * N: rows[f"{L} {b}"] = chunk_d(w[:8 * N])
    print("| Text | Chunk pairs | Median distance | Min | Max |\n|---|---:|---:|---:|---:|")
    for k, d in rows.items():
        print(f"| {k} | {len(d)} | {stt.median(d):.4f} | {min(d):.4f} | {max(d):.4f} |")
    lang_min = min(min(d) for k, d in rows.items() if k.split()[0] in ("Latin", "Italian", "Vietnamese"))
    t = rows["Timm generator"]
    for k in ("Bathing B", "Stars B"):
        m = stt.median(rows[k])
        print(f"{k}: median {m:.4f}; below every language chunk ({lang_min:.4f})? {m < lang_min}; inside Timm range [{min(t):.4f}, {max(t):.4f}]? {min(t) <= m <= max(t)}")
