"""T1422: recount under the reviewed convention. Usage: t1422_checks.py ZL3b-n.txt OUTDIR"""
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from t1422_common import UNITS, stats  # noqa: E402

LOGGED = dict(paragraph_only=True, braces="drop", tilde="join", ros=False, comma="split")
VARIANTS = [("committed loader (braces kept)", dict(braces="keep")),
            ("all locus types", dict(paragraph_only=False)),
            ("<~> breaks a word", dict(tilde="split")),
            ("fRos pages included", dict(ros=True)),
            ("comma joins", dict(comma="join"))]
# printed: results/t064.md and F059
PRINTED = {"A": {"mean": "4.11", "cv": "0.39", "skewness": "+0.26"},
           "B": {"mean": "4.60", "cv": "0.36", "skewness": "+0.11"}}
TIMM = {"mean": "4.23", "cv": "0.33", "skewness": "+0.32"}
LANGS = {"Latin": ("5.35", "0.49", "+0.66"), "Italian": ("4.38", "0.56", "+0.75"),
         "German": ("4.48", "0.45", "+1.61"), "Finnish": ("5.91", "0.47", "+0.83"),
         "Vietnamese": ("3.10", "0.31", "+0.37"), "Hungarian": ("4.96", "0.60", "+0.72"),
         "Turkish": ("6.13", "0.43", "+0.68"), "Hebrew": ("3.79", "0.32", "+0.33")}


def words(path, paragraph_only, braces, tilde, ros, comma):
    lang, out = {}, {"A": [], "B": []}
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        head = re.match(r"<(f\w+)>\s.*\$L=([AB])", raw)
        if head:
            if ros or re.fullmatch(r"f\d+[rv]\d?", head[1]):
                lang[head[1]] = head[2]
            continue
        locus = re.match(r"<(f\w+)\.\d+,([^>]*)>\s*(.*)", raw)
        if not locus or locus[1] not in lang:
            continue
        if paragraph_only and not re.fullmatch(r"[@+*=~&]?P\w?", locus[2]):
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", locus[3]).replace("<->", ".")
        if tilde == "split":
            text = text.replace("<~>", ".")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\{([^}]*)\}", r"\1" if braces == "keep" else "", text)
        text = text.replace(",", "." if comma == "split" else "")
        out[lang[locus[1]]] += [w for w in text.split(".") if re.fullmatch("[a-z]+", w)]
    return out


def measure(path, options):
    result = {}
    for lang, group in words(path, **options).items():
        for unit, size in (("glyphs", lambda w: len(UNITS.findall(w))), ("letters", len)):
            result[lang, unit] = stats([size(w) for w in group])
    return result


def show(name, value):
    return f"{value:+.2f}" if name == "skewness" else f"{value:.2f}"


def main():
    path, outdir = sys.argv[1], Path(sys.argv[2])
    runs = [("logged loader (braces deleted)", LOGGED)]
    runs += [(name, {**LOGGED, **change}) for name, change in VARIANTS]
    measured = {name: measure(path, options) for name, options in runs}
    with open(outdir / "readers.csv", "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["reader", "language", "unit", "tokens", "mean", "cv", "skewness"])
        for name, result in measured.items():
            for (lang, unit), (n, mean, cv, skew) in result.items():
                out.writerow([name, lang, unit, n, f"{mean:.6f}", f"{cv:.6f}", f"{skew:.6f}"])

    logged = measured["logged loader (braces deleted)"]
    kept = measured["committed loader (braces kept)"]
    value = {(lang, k): v for lang in "AB" for k, v in zip(("tokens", "mean", "cv", "skewness"), logged[lang, "glyphs"])}
    rows = []

    def add(name, target, recount, deciding, passed, committed="", tolerance="exact to printed digit"):
        rows.append([name, target, recount, committed, tolerance, deciding, passed])

    def exact(name, target, lang, key, unit="glyphs", deciding="yes"):
        i = ("tokens", "mean", "cv", "skewness").index(key)
        got = show(key, logged[lang, unit][i])
        add(name, target, got, deciding, "yes" if got == target else "no", show(key, kept[lang, unit][i]))

    for lang in "AB":
        for key in ("mean", "cv", "skewness"):
            exact(f"report {lang} {key} (glyphs)", PRINTED[lang][key], lang, key)
    exact("F059 CV low end (B)", "0.36", "B", "cv")
    exact("F059 CV high end (A)", "0.39", "A", "cv")
    exact("F059 skew A", "+0.26", "A", "skewness")
    exact("F059 skew B", "+0.11", "B", "skewness")
    for lang in "AB":
        for key in ("mean", "cv", "skewness"):
            exact(f"{lang} {key} in letters against printed", PRINTED[lang][key], lang, key, "letters", "no")

    separates = []
    for col, key in ((1, "cv"), (2, "skewness")):
        values = [float(v[col]) for v in LANGS.values()]
        low, high, timm = min(values), max(values), float(TIMM[key])
        flags = []
        for lang, printed in (("A", (False, True) if key == "cv" else (True, True)),
                              ("B", (False, True) if key == "cv" else (True, False))):
            calls = []
            for data in (logged, kept):
                v = float(show(key, data[lang, "glyphs"][2 if key == "cv" else 3]))
                calls.append((not low <= v <= high, abs(v - timm) <= 0.25 * timm))
            for label, i in (("outside language range", 0), ("within 25% of Timm", 1)):
                add(f"{key} {lang} {label}", printed[i], calls[0][i], "yes",
                    "yes" if calls[0][i] == printed[i] else "no", calls[1][i], "same truth value")
            flags.append(all(calls[0]))
        separates.append(all(flags))
    call = "supported" if any(separates) else "refuted"
    add("call: word-length shape separates", "refuted", call, "yes", "yes" if call == "refuted" else "no", "", "same call")

    for name, i, target in (("F059 language CV range low", 1, "0.31"), ("F059 language CV range high", 1, "0.60"),
                            ("F059 Hebrew skew", 2, "+0.33"), ("F059 Vietnamese skew", 2, "+0.37"),
                            ("F059 Latin skew", 2, "+0.66"), ("F059 German skew", 2, "+1.61")):
        language = name.split()[1]
        if language == "language":
            values = [v[i] for v in LANGS.values()]
            got = min(values, key=float) if name.endswith("low") else max(values, key=float)
        else:
            got = LANGS[language][i]
        add(name, target, got, "no", "yes" if got == target else "no", "", "against report table only")
    add("F059 Timm skew", "+0.32", TIMM["skewness"], "no", "yes", "", "against report table only")
    for language, v in {"Timm generator": tuple(TIMM.values()), **LANGS}.items():
        for key, printed in zip(("mean", "cv", "skewness"), v):
            add(f"report {language} {key}", printed, "taken as printed", "no", "not checked", "", "out of scope")

    with open(outdir / "checks.csv", "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["name", "T064", "recount_logged_loader", "recount_committed_loader", "tolerance", "deciding", "pass"])
        out.writerows(rows)
    deciding = [r for r in rows if r[5] == "yes"]
    print(f"deciding {sum(r[6] == 'yes' for r in deciding)}/{len(deciding)}")
    for r in rows:
        if r[6] == "no":
            print("fail", r[0], r[1], r[2], "deciding" if r[5] == "yes" else "not deciding")


main()
