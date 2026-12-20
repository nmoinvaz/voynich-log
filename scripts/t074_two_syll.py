"""T074: Latin/Italian/German in units of two syllables (within words) on the 8 measures. Usage: t074_two_syll.py REPO BIBLES WORK DL"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import compare8 as c8, slot_types as st  # noqa: E401,E402
from t042_syllables import VOW, syllabify  # noqa: E402

if __name__ == "__main__":
    c8.setup(sys.argv[1], sys.argv[4]); print(c8.header(), end="")
    for n in ("Latin", "Italian", "German"):
        units = []
        for w in st.bible(n)[:40000]:
            s = syllabify(w, VOW[n]); units += [list("".join(s[i:i + 2])) for i in range(0, len(s), 2)]
        m, ok = c8.score(units); print(c8.row(f"{n}, two syllables per unit", m, ok))
