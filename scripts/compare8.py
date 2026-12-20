"""Shared eight-measure comparison against the Voynich (from numeral_tables.py).

Tolerance per measure = 15% of the spread over the 14 fixed references of slot_types.py; a text
agrees on a measure if inside the Voynich A-B range widened by that tolerance. Reference and
Voynich measurements are cached in ../results/compare8_cache.json.
Use: import compare8 as c8; c8.setup(repo, dl); m, ok = c8.score(words)
"""
import json
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import datatypes_screen as ds  # noqa: E402
import numeral_tables as nt_  # noqa: E402
import repeat_screen as rs  # noqa: E402
import slot_types as st  # noqa: E402
import song_check as sc  # noqa: E402

CACHE = Path(__file__).resolve().parent.parent / "results" / "compare8_cache.json"
PCT = {"pair order", "place info", "two-way pairs", "top-5 share"}
REF, VOY, LO, HI = {}, {}, {}, {}


def references(repo):
    return {
        "Latin": st.bible("Latin"), "Italian": st.bible("Italian"), "German": st.bible("German"),
        "Turkish": st.bible("Turkish"), "Finnish": st.bible("Finnish"), "Hungarian": st.bible("Hungarian"),
        "Hindi": st.bible("Hindi"), "Hebrew": [[c for c in w if unicodedata.category(c)[0] == "L"] for w in st.bible("Hebrew", "NFD")],
        "Vietnamese": st.bible("Vietnamese", "NFD"), "Korean blocks": st.korean_blocks(),
        "Korean words": [list(unicodedata.normalize("NFD", "".join(w))) for w in st.bible("Korean")],
        "Roman numerals, random": st.roman(), "Chant": sc.melody_words(ds.chants(), "word"),
        "Timm generator": [sc.TOK.findall(w) for l in open(repo / "voynich_phase6/data/timm_generated_text.txt")
                           if not l.startswith("#") for w in l.split()]}


def setup(repo, dl):
    repo, dl = Path(repo), Path(dl)
    ds.DL = dl; rs.BIBLES = dl / "bible"; rs.REPO = repo
    if CACHE.exists():
        data = json.loads(CACHE.read_text())
    else:
        vy = rs.voynich_by_language()
        data = {"ref": {n: nt_.all_measures(w) for n, w in references(repo).items()},
                "voy": {L: nt_.all_measures([sc.TOK.findall(w) for w in vy[L]]) for L in "AB"}}
        CACHE.parent.mkdir(exist_ok=True); CACHE.write_text(json.dumps(data, indent=1))
    REF.update(data["ref"]); VOY.update(data["voy"])
    keys = list(VOY["A"])
    for k in keys:
        tol = 0.15 * (max(m[k] for m in REF.values()) - min(m[k] for m in REF.values()))
        LO[k] = min(VOY["A"][k], VOY["B"][k]) - tol; HI[k] = max(VOY["A"][k], VOY["B"][k]) + tol
    return keys


def agrees(m):
    return [k for k in LO if LO[k] <= m[k] <= HI[k]]


def score(words):
    m = nt_.all_measures(words)
    return m, agrees(m)


def fmt(k, v):
    return f"{v:.0%}" if k in PCT else f"{v:.2f}"


def header():
    keys = list(LO)
    out = "| Text | " + " | ".join(keys) + " | Agrees |\n|---|" + "---:|" * (len(keys) + 1) + "\n"
    for L in "AB":
        out += f"| **Voynich {L}** | " + " | ".join(f"**{fmt(k, VOY[L][k])}**" for k in keys) + " | |\n"
    return out


def row(name, m, ok):
    return f"| {name} | " + " | ".join(fmt(k, m[k]) + ("" if k in ok else " ✗") for k in LO) + f" | {len(ok)}/8 |"
