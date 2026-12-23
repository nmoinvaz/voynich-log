"""Independent recount of T042: syllabified Latin, Italian and German on the eight measures.

Usage: t1534_recount.py DL OUT
"""
import json
import sys
import unicodedata
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
ARGS = sys.argv[1:]
# the library's modules read REPO BIBLES WORK DL from argv at import
sys.argv[1:] = [str(REPO), str(Path(ARGS[0]) / "bible"), ARGS[1], ARGS[0]]
import compare8 as c8  # noqa: E402

LANGS = ("Latin", "Italian", "German")
CLUSTERS = ("sch", "ch", "ph", "th", "gn")


def is_vowel(c):
    return c in "æœ" or unicodedata.normalize("NFD", c)[0] in "aeiouy"


def consonants(run):
    out, i = [], 0
    while i < len(run):
        n = next((len(d) for d in CLUSTERS if "".join(run[i:i + len(d)]) == d), 1)
        out.append(run[i:i + n]); i += n
    return out


def syllables(word):
    nuclei = []
    for i, c in enumerate(word):
        if is_vowel(c):
            if nuclei and nuclei[-1][1] == i:
                nuclei[-1][1] = i + 1
            else:
                nuclei.append([i, i + 1])
    cuts = [0]
    for (_, end), (start, _) in zip(nuclei, nuclei[1:]):
        units = consonants(word[end:start])
        onset = 1
        if len(units) >= 2 and "".join(units[-1]) in ("l", "r") and "".join(units[-2]) in tuple("bcdfgpt"):
            onset = 2
        cuts.append(start - sum(len(u) for u in units[-onset:]))
    cuts.append(len(word))
    return [word[a:b] for a, b in zip(cuts, cuts[1:])]


def main(dl, out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    c8.setup(REPO, dl)
    res = {}
    for lang in LANGS:
        units = [s for w in c8.st.bible(lang) for s in syllables(w)]
        m, ok = c8.score(units)
        res[lang] = {"units": len(units), "measures": m, "agrees": ok}
    for name, m in [("Voynich A", c8.VOY["A"]), ("Voynich B", c8.VOY["B"])] + [
            (n, c8.REF[n]) for n in ("Vietnamese", "Timm generator")]:
        res[name] = {"measures": m, "agrees": c8.agrees(m)}
    (out / "blind.json").write_text(json.dumps(res, indent=1) + "\n")
    table = c8.header() + "".join(
        c8.row(n, r["measures"], r["agrees"]) + "\n" for n, r in res.items() if not n.startswith("Voynich"))
    (out / "blind.md").write_text(table)
    print(table)
    print("modules loaded from scripts/:", sorted(
        n for n, mod in sys.modules.items()
        if str(getattr(mod, "__file__", "") or "").startswith(str(REPO / "scripts"))))


if __name__ == "__main__":
    main(*ARGS)
