"""T046: more monosyllabic/isolating languages on the 8 measures. T047: Vietnamese with tones or all marks dropped.
Usage: t046_047_mono.py REPO BIBLES WORK DL"""
import sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import compare8 as c8, slot_types as st  # noqa: E401,E402

TONES = {"\u0300", "\u0301", "\u0303", "\u0309", "\u0323"}

if __name__ == "__main__":
    c8.setup(sys.argv[1], sys.argv[4])
    print(c8.header(), end="")
    print("| *T046: more one-syllable-per-word languages* |" + " |" * 9)
    for n in ("Thai-tok", "Burmese", "Paite", "Chinantec-NT", "Ewe-NT", "Maori", "Vietnamese-tok", "Cherokee-NT"):
        w = [x for x in st.bible(n, "NFD") if x][:40000]
        m, ok = c8.score(w); print(c8.row(n, m, ok))
    print("| *T047: Vietnamese in a reduced script* |" + " |" * 9)
    vi = st.bible("Vietnamese", "NFD")
    for name, keep in (("tones dropped", lambda c: c not in TONES),
                       ("all marks dropped", lambda c: unicodedata.category(c) != "Mn")):
        w = [[c for c in x if keep(c)] for x in vi]; m, ok = c8.score([x for x in w if x])
        print(c8.row(f"Vietnamese, {name}", m, ok))
    print(c8.row("Vietnamese (reference)", c8.REF["Vietnamese"], c8.agrees(c8.REF["Vietnamese"])))
