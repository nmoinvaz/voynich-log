"""T1535: independent recount of T074 (two-syllable units of Latin, Italian, German on the 8 measures).

Syllabifier written from results/t074.md and results/t042.md only (blind pass, rule in
results/t1535/plan.md). Shared measure library: compare8, numeral_tables, slot_types.
Use: python3 -I -B scripts/t1535_recount.py DL OUT   (DL = folder holding bible/ and ivtff/)
"""
import csv
import random
import re
import statistics
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
DL = Path(sys.argv[1])
OUT = Path(sys.argv[2])
sys.argv = [sys.argv[0], str(REPO), str(DL / "bible"), str(OUT), str(DL)]
sys.path.insert(0, str(HERE))

try:
    import ctypes
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception:
    pass

import compare8 as c8  # noqa: E402
import numeral_tables as nt_  # noqa: E402
import slot_types as st  # noqa: E402

LANGS = ("Latin", "Italian", "German")
ATOMS = {
    "Latin": ("qu", "ph", "th", "ch", "rh"),
    "Italian": ("qu", "ch", "gh", "gn", "sc"),
    "German": ("sch", "qu", "ch", "ph", "th", "ck"),
}
STOPS = {"Latin": "bcdfgpt", "Italian": "bcdfgpt", "German": "bcdfgkpt"}
S_SET = "bcdfgmnpqtv"
OPT = {"s_split": False}


def is_vowel(tok):
    return len(tok) == 1 and unicodedata.normalize("NFD", tok)[0] in "aeiouy"


def tokens(word, lang):
    out, i, w = [], 0, "".join(word)
    atoms = sorted(ATOMS[lang], key=len, reverse=True)
    while i < len(w):
        for a in atoms:
            if w.startswith(a, i):
                out.append(a); i += len(a); break
        else:
            out.append(w[i]); i += 1
    return out


def legal(onset, lang):
    n = len(onset)
    if n == 1:
        return True
    if lang == "Latin" or lang == "German":
        return n == 2 and onset[0] in STOPS[lang] and onset[1] in "lr"
    if n == 2:
        return (onset[0] in STOPS[lang] and onset[1] in "lr") or (onset[0] == "s" and onset[1] in S_SET)
    return n == 3 and onset[0] == "s" and onset[1] in "bcdfgpt" and onset[2] in "lr"


def syllables(word, lang):
    toks = tokens(word, lang)
    runs, i = [], 0
    while i < len(toks):
        if is_vowel(toks[i]):
            j = i
            while j < len(toks) and is_vowel(toks[j]):
                j += 1
            runs.append((i, j)); i = j
        else:
            i += 1
    if not runs:
        return ["".join(toks)]
    cuts = []
    for (a0, a1), (b0, b1) in zip(runs, runs[1:]):
        cl = toks[a1:b0]
        k = 1
        for m in range(min(3, len(cl)), 0, -1):
            if legal(cl[-m:], lang):
                k = m; break
        cuts.append(b0 - k)
    out, prev = [], 0
    for c in cuts:
        out.append("".join(toks[prev:c])); prev = c
    out.append("".join(toks[prev:]))
    return out


def units_of(words, lang):
    units = []
    for w in words:
        s = syllables(w, lang)
        for i in range(0, len(s), 2):
            units.append(list("".join(s[i:i + 2])))
    return units


def report_rows():
    rows = {}
    for n, line in enumerate((REPO / "results" / "t074.md").read_text(encoding="utf-8").splitlines(), 1):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        for L in LANGS:
            if cells[0] == f"{L}, two syllables per unit":
                rows[L] = (n, cells[1:])
    return rows


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    keys = c8.setup(REPO, DL)
    rep = report_rows()
    assert [syllables(list(w), "Latin") for w in ("principio", "creavit", "terram", "spiritus")] == [
        ["prin", "ci", "pio"], ["crea", "vit"], ["ter", "ram"], ["spi", "ri", "tus"]]
    lines, checks, md = [], [], []
    for L in LANGS:
        words = st.bible(L)
        units = units_of(words, L)
        used = [u for u in units if u][:st.CAP]
        with open(OUT / f"units_{L.lower()}.txt", "w", encoding="utf-8", newline="\n") as f:
            for u in used:
                f.write("".join(u) + "\n")
        m, ok = c8.score(units)
        spread = [nt_.near_ratio(used, seed=s) for s in range(1, 21)]
        sd = statistics.pstdev(spread)
        n_syll = sum(len(syllables(w, L)) for w in words)
        lines.append((L, len(words), n_syll, len(units), len(used), sd))
        md.append(c8.row(f"{L}, two syllables per unit", m, ok))
        n, cells = rep[L]
        for k, cell in zip(keys, cells[:8]):
            mine = c8.fmt(k, m[k]) + ("" if k in ok else " ✗")
            checks.append([L, k, mine, cell, "match" if mine == cell else "FAIL",
                           f"results/t074.md:{n}", f"{m[k]:.6f}"])
        mine = f"{len(ok)}/8"
        checks.append([L, "score", mine, cells[8], "match" if mine == cells[8] else "FAIL",
                       f"results/t074.md:{n}", ""])
        checks.append([L, "near-ratio seed sd (seeds 1-20)", f"{sd:.6f}", "", "info", "", ""])
    with open(OUT / "checks.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["language", "measure", "mine", "t074.md", "result", "case", "raw"])
        w.writerows(checks)
    with open(OUT / "counts.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["language", "words", "syllables", "units", "units_scored", "near_ratio_sd"])
        for L, a, b, c, d, sd in lines:
            w.writerow([L, a, b, c, d, f"{sd:.6f}"])
    (OUT / "table.md").write_text(c8.header() + "\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print((OUT / "table.md").read_text(encoding="utf-8"))
    print(sum(1 for c in checks if c[4] == "FAIL"), "failing checks of", sum(1 for c in checks if c[4] != "info"))


main()
