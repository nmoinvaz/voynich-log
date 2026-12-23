"""Recount under the reviewed code's conventions. Usage: t1410_check.py OUTDIR [IVTFF_DIR]"""
import csv
import math
import re
import sys
from collections import Counter
from pathlib import Path

OUT = Path(sys.argv[1])
DATA = Path(sys.argv[2]) if len(sys.argv) > 2 else Path.home() / "Source/voynich-log/dl/ivtff"
CODE = {"loci": "paragraph", "words": "a-z", "tilde": "join", "step": 500, "pages": "numbered"}
BLIND = {"loci": "all", "words": "no-?", "tilde": "split", "step": 1000, "pages": "all"}
LOADERS = {"logged": "delete", "committed": "keep"}


def clean(text, braces, o):
    text = text.replace("<->", " ")
    if o["tilde"] == "split":
        text = text.replace("<~>", " ")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", text)
    text = re.sub(r"\{([^}]*)\}", r"\1" if braces == "keep" else "", text)
    text = re.sub(r"@(\d+);", lambda m: chr(0xE000 + int(m.group(1))), text)
    words = [w for w in re.split(r"[.,\s]+", text) if w]
    if o["words"] == "a-z":
        return [w for w in words if re.fullmatch(r"[a-z]+", w)]
    return [w for w in words if "?" not in w]


def streams(braces, o):
    out, lang = {"A": [], "B": []}, None
    for line in (DATA / "ZL3b-n.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            continue
        locus = re.match(r"<(f\w+)\.\d+,[^>](\w)\w?>\s*(.*)", line)
        if locus:
            if o["pages"] == "numbered" and not re.fullmatch(r"f\d+[rv]\d?", locus[1]):
                continue
            if lang in out and (o["loci"] == "all" or locus[2] == "P"):
                out[lang] += clean(locus[3], braces, o)
            continue
        page = re.match(r"<f\w+>\s*(?:<!(.*)>)?", line)
        if page:
            found = re.search(r"\$L=(\w)", page[1] or "")
            lang = found[1] if found else None
    return out


def slope(points):
    xs, ys = zip(*points)
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    return sum((x - mx) * (y - my) for x, y in points) / sum((x - mx) ** 2 for x in xs)


def zipf(tokens):
    freqs = sorted(Counter(tokens[:10000]).values(), reverse=True)
    return slope([(math.log(r), math.log(freqs[r - 1])) for r in range(10, min(1000, len(freqs)) + 1)])


def heaps(tokens, step):
    ns = range(1000, min(20000, len(tokens)) + 1, step)
    return slope([(math.log(n), math.log(len(set(tokens[:n])))) for n in ns])


def measure(braces, o):
    return {lang: {"tokens": len(t), "zipf": zipf(t), "heaps": heaps(t, o["step"])}
            for lang, t in streams(braces, o).items()}


def write(name, rows):
    with open(OUT / name, "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)


got = {name: measure(braces, CODE) for name, braces in LOADERS.items()}

targets = []  # name, printed value, key, lang, places
for lang, tokens, z, z2, h, h2 in (("A", 11232, "-1.037", "-1.04", "0.725", "0.73"),
                                    ("B", 23039, "-1.216", "-1.22", "0.677", "0.68")):
    targets += [(f"report tokens {lang}", str(tokens), "tokens", lang, 0),
                (f"report zipf {lang}", z, "zipf", lang, 3),
                (f"F082 zipf {lang}", z2, "zipf", lang, 2),
                (f"report heaps {lang}", h, "heaps", lang, 3),
                (f"F083 heaps {lang}", h2, "heaps", lang, 2)]

def source(name, lang):
    if name.startswith("F08"):
        return f"findings.csv:{83 if name.startswith('F082') else 84}"
    return f"results/t084_085.md:{3 + 'AB'.index(lang)}"


rows = [["name", "T084/T085", "recount", "tolerance", "deciding", "pass", "committed_loader", "committed_pass", "source"]]
for name, printed, key, lang, places in targets:
    values = [got[loader][lang][key] for loader in LOADERS]
    shown = [str(v) if key == "tokens" else f"{v:.6f}" for v in values]
    ok = ["yes" if f"{v:.{places}f}" == printed else "no" for v in values]
    tolerance = "exact" if key == "tokens" else f"rounds to {places} places"
    rows.append([name, printed, shown[0], tolerance, "yes", ok[0], shown[1], ok[1], source(name, lang)])

# printed language range and Timm value, taken as given
for label, key, lo, hi, timm, margin in (("zipf", "zipf", -1.329, -0.888, -0.990, 0.05),
                                         ("heaps", "heaps", 0.582, 0.814, 0.803, 0.03)):
    for lang in "AB":
        calls = []
        for loader in LOADERS:
            v = got[loader][lang][key]
            inside = lo <= v <= hi
            calls.append(f"language={inside} generator={abs(v - timm) <= margin and not inside}")
        want = "language=True generator=False"
        rows.append([f"call {label} {lang}", want, calls[0], "exact", "yes", "yes" if calls[0] == want else "no",
                     calls[1], "yes" if calls[1] == want else "no",
                     f"results/t084_085.md:{(11 if key == 'zipf' else 13) + 'AB'.index(lang)}"])
for name, value in (("Timm tokens", "10832"), ("Timm zipf", "-0.990"), ("Timm heaps", "0.803"),
                    ("language zipf range", "-1.329 to -0.888"), ("language heaps range", "0.582 to 0.814"),
                    ("language rows tokens", "30000"), ("Latin zipf / heaps", "-0.909 / 0.814"),
                    ("Italian zipf / heaps", "-1.165 / 0.752"), ("German zipf / heaps", "-1.166 / 0.714"),
                    ("Finnish zipf / heaps", "-0.888 / 0.808"), ("Vietnamese zipf / heaps", "-1.329 / 0.582")):
    rows.append([name, value, "", "out of scope", "no", "not checked", "", "", "results/t084_085.md"])
write("checks.csv", rows)

# one step at a time, switched from the code's convention to the blind pass's
effects = [["step", "code_convention", "blind_convention", "loader", "lang", "tokens", "zipf", "heaps"]]
for loader, braces in LOADERS.items():
    for step, o in [("code", CODE)] + [(k, {**CODE, k: BLIND[k]}) for k in CODE]:
        for lang, m in measure(braces, o).items():
            effects.append([step, CODE.get(step, ""), BLIND.get(step, ""), loader, lang, m["tokens"],
                            f"{m['zipf']:.6f}", f"{m['heaps']:.6f}"])
write("effects.csv", effects)
for r in rows:
    print(",".join(r))
