"""T042: Latin, Italian and German split into syllables, one syllable per unit, on the 8 measures.
Usage: t042_syllables.py REPO BIBLES WORK DL"""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import compare8 as c8, slot_types as st  # noqa: E401,E402

VOW = {"Latin": "aeiouy", "Italian": "aeiouàèéìòùí", "German": "aeiouäöüy"}
ONSET = re.compile(r"^([bcdfgkpt][lr]|qu|ch|th|ph|gn|sc|sch|st|sp|pf|tz|gl)$")

def syllabify(w, vowels):
    w = "".join(w)
    parts = re.findall(rf"[^{vowels}]*[{vowels}]+", w)
    if not parts:
        return [w]
    tail = w[len("".join(parts)):]
    parts[-1] += tail
    out = [parts[0]]
    for p in parts[1:]:
        m = re.match(rf"([^{vowels}]*)(.*)", p); cons, rest = m[1], m[2]
        if len(cons) <= 1:
            out.append(cons + rest)
        else:
            k = 2 if ONSET.match(cons[-2:]) else 1
            if len(cons) >= 3 and ONSET.match(cons[-3:]): k = 3
            out[-1] += cons[:-k]; out.append(cons[-k:] + rest)
    return out

if __name__ == "__main__":
    c8.setup(sys.argv[1], sys.argv[4])
    print(c8.header(), end="")
    for lang, v in VOW.items():
        sylls = [list(s) for w in st.bible(lang)[:40000] for s in syllabify(w, v)]
        m, ok = c8.score(sylls)
        print(c8.row(f"{lang}, one syllable per unit", m, ok))
    print(c8.row("Vietnamese (reference)", c8.REF["Vietnamese"], c8.agrees(c8.REF["Vietnamese"])))
    print(c8.row("Timm generator (control)", c8.REF["Timm generator"], c8.agrees(c8.REF["Timm generator"])))
    print("example:", " ".join("-".join(syllabify(w, VOW["Latin"])) for w in [list(x) for x in ("principio", "creavit", "terram", "spiritus")]))
