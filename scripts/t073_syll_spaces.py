"""T073: space F1 for syllabified Latin, Italian, German vs Voynich. Usage: t073_syll_spaces.py REPO BIBLES WORK DL"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t042_syllables import VOW, syllabify  # noqa: E402
from t067_space_pred import f1  # noqa: E402

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); R = {}
    for L in "AB": R[f"Voynich {L}"] = f1([[vx.glyphs(w) for w in r["words"]] for r in vx.lines() if r["lang"] == L])
    for n in ("Latin", "Italian", "German"):
        s = [list(x) for w in vx.bible(n)[:30000] for x in syllabify(list(w), VOW[n])]
        R[f"{n}, syllable per unit"] = f1([s[i:i + 8] for i in range(0, len(s), 8)])
    print("| Text | Space F1 |\n|---|---:|")
    for n, v in R.items(): print(f"| {n} | {v:.3f} |")
    sv = [v for n, v in R.items() if "syllable" in n]
    for L in "AB": print(f"Voynich {L}: {R[f'Voynich {L}']:.3f}; inside syllabified range [{min(sv):.3f}, {max(sv):.3f}]? {min(sv) <= R[f'Voynich {L}'] <= max(sv)}")
