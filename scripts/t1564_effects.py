"""Turn each reviewed convention off in turn and write unstated.csv.
Usage: t1564_effects.py REPO DL WORK"""
import csv
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from t1564_code import SWITCHES  # noqa: E402

REPO, DL, WORK = map(Path, sys.argv[1:4])
CODE = "scripts/t325_oddity_screen.py"
STEPS = {
    "rosettes": ("fRos left out (page pattern f<number><r|v>)", "kept", "scripts/t130_133.py:15"),
    "tilde": ("<~> deleted, so the words on both sides join", "splits words", "scripts/t130_133.py:19"),
    "paragraph": ("paragraph starts at <%>, an @ locus or a new page; <$> ignored",
                  "<%> to <$>", f"{CODE}:30"),
    "uppercase": ("words with capital letters dropped", "lower-cased", "scripts/t130_133.py:20"),
    "hplace": ("place in line is first, second, middle or last", "no second", f"{CODE}:36"),
    "lineclass": ("line class is first, last or other line of the paragraph", "first or not", f"{CODE}:37"),
    "vplace": ("vertical place in paragraph is the line index capped at 4", "exact index", f"{CODE}:53"),
    "rankfrom": ("same-rank pairs start at the second word", "from the first", f"{CODE}:57"),
    "rankkey": ("same-rank stratum adds rank capped at 5 and a last-word flag", "rank only", f"{CODE}:57"),
    "selfpair": ("no self pair means not the first word itself; the next line's start may draw "
                 "any word of the first line but that one", "no word of the first line", f"{CODE}:90"),
    "singletons": ("strata of one pair are skipped, which changes no value", "not skipped", f"{CODE}:74"),
    "lencap": ("length capped at 7", "uncapped", f"{CODE}:59"),
    "nwcap": ("words per line capped at 14", "uncapped", f"{CODE}:47"),
    "latinfold": ("Latin v read as u and j as i, tags read as spaces", "plain a-z", "scripts/t223_solver3.py:20"),
    "latinstart": ("Latin B starts at word 60,000 and wraps", "word 0", f"{CODE}:218"),
    "latinletters": ("Latin words split into single letters", "ch and sh as one glyph", f"{CODE}:168"),
    "planted": ("planting swaps the last glyph; avoidance picks among the six commonest finals",
                "whole words swapped", f"{CODE}:145"),
    "negative": ("negatives shuffle within paragraph, place in line and line class",
                 "within paragraph", f"{CODE}:124"),
    "linestyle": ("line-style shuffles only the middle words of each line",
                  "first, middle and last places within the paragraph", f"{CODE}:134"),
}
TEXTS = ("voynich", "latin", "planted", "neg1", "neg2", "neg3", "linestyle")


def summary(folder):
    docs = {(t, lg): json.loads((folder / f"{t}_{lg}_sreplay.json").read_text())
            for t in TEXTS for lg in "AB"}

    def z(lang, pair):
        rows = docs["planted", lang]["rows"]
        return next(r["same_z"] for r in rows if r["pair"] == pair and r["feat"] == "L-L")

    out = {f"{t} {lg}": docs[t, lg]["odd"] for t in ("voynich", "latin") for lg in "AB"}
    out["negatives"] = sum(docs[f"neg{k}", lg]["odd"] for k in (1, 2, 3) for lg in "AB")
    out["planted"] = sum(docs["planted", lg]["odd"] for lg in "AB")
    out["linestyle"] = sum(docs["linestyle", lg]["odd"] for lg in "AB")
    out["rhyme A"], out["rhyme B"] = round(z("A", "h1"), 1), round(z("B", "h1"), 1)
    out["margin A"], out["margin B"] = round(z("A", "ee"), 1), round(z("B", "ee"), 1)
    found = min(out["rhyme A"], out["rhyme B"]) >= 4 and max(out["margin A"], out["margin B"]) <= -4
    out["call"] = "scored" if found and out["negatives"] <= 3 else "control-failed"
    return out


WORK.mkdir(parents=True, exist_ok=True)
base = summary(REPO / "results" / "t1564" / "code")
table = []
for name in SWITCHES:
    folder = WORK / name
    with open(WORK / f"{name}.log", "w") as log:
        subprocess.run([sys.executable, "-I", "-B", str(HERE / "t1564_code.py"), str(DL),
                        str(folder), "replay", "--off", name], check=True, stderr=log)
    got = summary(folder)
    step, other, where = STEPS[name]
    changed = "; ".join(f"{k} {base[k]} -> {got[k]}" for k in base if base[k] != got[k])
    table.append({"step": name, "code": step, "other_reading": other, "where": where,
                  "effect_with_other_reading": changed or "none on these values", "call": got["call"]})
    print(name, changed or "none", file=sys.stderr)

with open(REPO / "results" / "t1564" / "unstated.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, list(table[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(table)
