"""T064: skewness and coefficient of variation of word length. Usage: t064_wordlen.py REPO BIBLES WORK DL"""
import statistics as stt, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import slot_types as st, vx  # noqa: E401,E402

def shape(lens):
    m = stt.mean(lens); sd = stt.pstdev(lens)
    return sd / m, sum((x - m) ** 3 for x in lens) / len(lens) / sd ** 3

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4])
    texts = {"Voynich A": [len(vx.glyphs(w)) for w in vx.voynich("A")], "Voynich B": [len(vx.glyphs(w)) for w in vx.voynich("B")],
             "Timm generator": [len(vx.glyphs(w)) for w in vx.timm()]}
    langs = ["Latin", "Italian", "German", "Finnish", "Vietnamese", "Hungarian", "Turkish", "Hebrew"]
    for n in langs:
        texts[n] = [len([c for c in w if unicodedata.category(c)[0] == "L"]) for w in st.bible(n, "NFD")[:40000]]
    print("| Text | Mean length | CV | Skewness |\n|---|---:|---:|---:|"); res = {}
    for n, l in texts.items():
        cv, sk = shape(l); res[n] = (cv, sk); print(f"| {n} | {stt.mean(l):.2f} | {cv:.2f} | {sk:+.2f} |")
    for i, k in ((0, "CV"), (1, "skewness")):
        lv = [res[n][i] for n in langs]; t = res["Timm generator"][i]
        for L in "AB":
            v = res[f"Voynich {L}"][i]
            print(f"{k} Voynich {L} {v:.2f}: outside languages [{min(lv):.2f}, {max(lv):.2f}]? {not min(lv) <= v <= max(lv)}; within 25% of Timm ({t:.2f})? {abs(v - t) <= 0.25 * abs(t)}")
