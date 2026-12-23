"""T1535: independent recount of T074 (two-syllable units of Latin, Italian, German on the 8 measures).

Own syllabifier, written from results/t074.md and results/t042.md (blind pass, rule in
results/t1535/plan.md), with four switches that move it to the conventions found in the reviewed code
afterwards. Shared measure library: compare8, numeral_tables, slot_types.
Use: python3 -X utf8 -I -B scripts/t1535_recount.py DL OUT [--reader blind|reviewed] [--toggles]
     (DL = folder holding bible/ and ivtff/)
"""
import csv
import re
import statistics
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
DL = Path(sys.argv[1])
OUT = Path(sys.argv[2])
ARGS = sys.argv[3:]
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
    "Latin": ("ph", "th", "ch", "rh"),
    "Italian": ("ch", "gh", "gn", "sc"),
    "German": ("sch", "ch", "ph", "th", "ck"),
}
STOPS = {"Latin": "bcdfgpt", "Italian": "bcdfgpt", "German": "bcdfgkpt"}
S_SET = "bcdfgmnpqtv"
VOWLIST = {"Latin": "aeiouy", "Italian": "aeiouàèéìòùí", "German": "aeiouäöüy"}
ONSET = re.compile(r"^([bcdfgkpt][lr]|qu|ch|th|ph|gn|sc|sch|st|sp|pf|tz|gl)$")
BLIND = {"vow": "nfd", "qu": "atom", "table": "mine", "cap": "all"}
REVIEWED = {"vow": "list", "qu": "vowel", "table": "rev", "cap": "40000"}
OPT = dict(BLIND)


def is_vowel(tok, lang):
    if len(tok) != 1:
        return False
    if OPT["vow"] == "list":
        return tok in VOWLIST[lang]
    return unicodedata.normalize("NFD", tok)[0] in "aeiouy"


def tokens(word, lang):
    atoms = list(ATOMS[lang]) if OPT["table"] == "mine" else []
    if OPT["qu"] == "atom":
        atoms.append("qu")
    atoms.sort(key=len, reverse=True)
    out, i, w = [], 0, "".join(word)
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
    if OPT["table"] == "rev":
        return bool(ONSET.match("".join(onset)))
    if lang == "Latin" or lang == "German":
        return n == 2 and onset[0] in STOPS[lang] and onset[1] in "lr"
    if n == 2:
        return (onset[0] in STOPS[lang] and onset[1] in "lr") or (onset[0] == "s" and onset[1] in S_SET)
    return n == 3 and onset[0] == "s" and onset[1] in "bcdfgpt" and onset[2] in "lr"


def syllables(word, lang):
    toks = tokens(word, lang)
    runs, i = [], 0
    while i < len(toks):
        if is_vowel(toks[i], lang):
            j = i
            while j < len(toks) and is_vowel(toks[j], lang):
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


def words_of(lang):
    w = st.bible(lang)
    return w if OPT["cap"] == "all" else w[:int(OPT["cap"])]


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


def evaluate(out, spread, keys, rep):
    out and out.mkdir(parents=True, exist_ok=True)
    counts, checks, md = [], [], []
    for L in LANGS:
        words = words_of(L)
        units = units_of(words, L)
        used = [u for u in units if u][:st.CAP]
        if out:
            with open(out / f"units_{L.lower()}.txt", "w", encoding="utf-8", newline="\n") as f:
                for u in used:
                    f.write("".join(u) + "\n")
            with open(out / f"syllables_{L.lower()}.txt", "w", encoding="utf-8", newline="\n") as f:
                for w in words[:40000]:
                    f.write("-".join(syllables(w, L)) + "\n")
        m, ok = c8.score(units)
        sd = statistics.pstdev([nt_.near_ratio(used, seed=s) for s in range(1, 21)]) if spread else float("nan")
        counts.append((L, len(words), sum(len(syllables(w, L)) for w in words), len(units), len(used), sd))
        md.append(c8.row(f"{L}, two syllables per unit", m, ok))
        n, cells = rep[L]
        for k, cell in zip(keys, cells[:8]):
            mine = c8.fmt(k, m[k]) + ("" if k in ok else " ✗")
            checks.append([L, k, mine, cell, "match" if mine == cell else "FAIL",
                           f"results/t074.md:{n}", f"{m[k]:.6f}"])
        mine = f"{len(ok)}/8"
        checks.append([L, "score", mine, cells[8], "match" if mine == cells[8] else "FAIL",
                       f"results/t074.md:{n}", ""])
    return counts, checks, md


def write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header); w.writerows(rows)


def main():
    reader = ARGS[ARGS.index("--reader") + 1] if "--reader" in ARGS else "blind"
    keys = c8.setup(REPO, DL)
    rep = report_rows()
    OPT.update(BLIND if reader == "blind" else REVIEWED)
    assert [syllables(list(w), "Latin") for w in ("principio", "creavit", "terram", "spiritus")] == [
        ["prin", "ci", "pio"], ["crea", "vit"], ["ter", "ram"], ["spi", "ri", "tus"]]
    if "--toggles" in ARGS:
        rows = []
        steps = [("blind", {}), ("vow=list", {"vow": "list"}), ("qu=vowel", {"qu": "vowel"}),
                 ("table=rev", {"table": "rev"}), ("cap=40000", {"cap": "40000"}),
                 ("vow+qu", {"vow": "list", "qu": "vowel"}),
                 ("vow+qu+table", {"vow": "list", "qu": "vowel", "table": "rev"}),
                 ("reviewed (all four)", dict(REVIEWED))]
        for name, change in steps:
            OPT.update(BLIND); OPT.update(change)
            _, checks, _ = evaluate(None, False, keys, rep)
            bad = [f"{c[0]} {c[1]}" for c in checks if c[4] == "FAIL"]
            rows.append([name, len(bad), "; ".join(bad)])
            print(name, len(bad), flush=True)
        OUT.mkdir(parents=True, exist_ok=True)
        write_csv(OUT / "toggles.csv", ["switches moved to the reviewed convention", "failing of 27", "failing cells"], rows)
        return
    counts, checks, md = evaluate(OUT, True, keys, rep)
    write_csv(OUT / "checks.csv", ["language", "measure", "mine", "t074.md", "result", "case", "raw"], checks)
    write_csv(OUT / "counts.csv", ["language", "words", "syllables", "units", "units_scored", "near_ratio_sd_seeds_1_20"],
              [[a, b, c, d, e, f"{sd:.6f}"] for a, b, c, d, e, sd in counts])
    (OUT / "table.md").write_text(c8.header() + "\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print((OUT / "table.md").read_text(encoding="utf-8"))
    print(sum(1 for c in checks if c[4] == "FAIL"), "failing checks of", len(checks))


main()
