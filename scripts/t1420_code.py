"""T1420 recount under T203's code conventions, with each plan-open step flipped one at a time.

Written after the blind counts were pushed. Its own parse; nothing is imported from T203.
"""
import csv
import json
import math
import random
import re
import sys
from pathlib import Path

ZL = Path.home() / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")
DRAWS = 2000
SEED = 1420

CODE = {
    "pages": "numbered",
    "braces": "keep",
    "tags": "delete",
    "apostrophe": "drop word",
    "slash_locus": "skip",
    "unit": "eva letter",
}
FLIPS = {
    "pages": "all",
    "braces": "delete",
    "tags": "word break",
    "apostrophe": "delete sign",
    "slash_locus": "read",
    "unit": "glyph",
}


def words(text, how):
    text = re.sub(r"<![^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".")
    text = re.sub(r"<[^>]*>", "." if how["tags"] == "word break" else "", text)
    text = re.sub(r"\{([^}]*)\}", r"\1" if how["braces"] == "keep" else "", text)
    if how["apostrophe"] == "delete sign":
        text = text.replace("'", "")
    return [w for w in text.strip().replace(",", ".").split(".") if re.fullmatch(r"[a-z]+", w)]


def load(how):
    page = r"f\d+[rv]\d?" if how["pages"] == "numbered" else r"f\w+"
    mark = r"[@+*=~&]?" if how["slash_locus"] == "skip" else r"[@+*=~&/]?"
    locus = re.compile(rf"<{page}\.\d+,{mark}([LP])\w?>\s*(.*)")
    types = {"L": set(), "P": set()}
    for line in ZL.read_text(encoding="utf-8").splitlines():
        m = locus.match(line)
        if m:
            types[m[1]].update(words(m[2], how))
    return types["L"], types["P"]


def matched(labels, text):
    n = used = total = 0
    for k, lab in labels.items():
        if text.get(k):
            total += len(lab) * sum(text[k]) / len(text[k])
            used += len(lab)
    return total / used


def compare(how):
    labels, text = load(how)
    size = len if how["unit"] == "eva letter" else lambda w: len(GLYPH.findall(w))
    sides = ({}, {})
    for side, group in enumerate((labels, text)):
        for w in sorted(group):
            if w.startswith("o") and len(w) > 1:
                sides[side].setdefault(size(w), []).append(w[1:] in text)
    lab, ref = sides
    n = sum(map(len, lab.values()))
    known = sum(map(sum, lab.values()))
    text_share = matched(lab, ref)
    observed = known / n - text_share

    rng = random.Random(SEED)
    pools = {k: lab.get(k, []) + ref.get(k, []) for k in sorted(set(lab) | set(ref))}
    hits = 0
    for _ in range(DRAWS):
        a, b = {}, {}
        for k, pool in pools.items():
            rng.shuffle(pool)
            cut = len(lab.get(k, []))
            if cut:
                a[k] = pool[:cut]
            b[k] = pool[cut:]
        hits += sum(map(sum, a.values())) / n - matched(a, b) >= observed - 1e-12
    return {
        "label_o_types": n,
        "label_known": known,
        "label_share": known / n,
        "text_share": text_share,
        "difference": observed,
        "perm_hits": hits,
        "p": (1 + hits) / (1 + DRAWS),
        "labels_in_bins_without_text": sum(len(v) for k, v in lab.items() if not ref.get(k)),
        "text_o_types": sum(map(len, ref.values())),
    }


def p_tolerance(p_t, p_own, hits_own, digits):
    half = 0.5 * 10 ** -digits
    edge = 1 / (DRAWS + 1)
    if any(p <= edge + half or p >= 1 for p in (p_t, p_own)):
        pbar = (round(p_t * (DRAWS + 1)) - 1 + hits_own + 1) / (2 * DRAWS + 2)
        se_t = se_own = math.sqrt(pbar * (1 - pbar) / DRAWS)
    else:
        se_own = se_t = math.sqrt(p_own * (1 - p_own) / DRAWS)
    return 4 * math.hypot(se_t, se_own) + half


def checks(r):
    call = "prefix-like" if r["difference"] >= 0.10 and r["p"] < 0.01 else "refuted"
    rows = [
        ("label o- types", "380", str(r["label_o_types"]), "exact"),
        ("known after dropping o, labels", "43.7%", f"{r['label_share']:.1%}", "exact"),
        ("known after dropping o, text length-matched", "47.8%", f"{r['text_share']:.1%}", "exact"),
        ("difference", "-4.1%", f"{r['difference']:+.1%}", "exact"),
    ]
    out = [[*row, "yes" if row[1] == row[2] else "no", "yes"] for row in rows]
    for name, printed, digits in (("p, report table", "0.9240", 4), ("p, F205", "0.92", 2)):
        tol = p_tolerance(float(printed), r["p"], r["perm_hits"], digits)
        ok = "yes" if abs(r["p"] - float(printed)) <= tol else "no"
        out.append([name, printed, f"{r['p']:.4f}", f"{tol:.4f}", ok, "yes"])
    out.append(["call", "refuted", call, "same call", "yes" if call == "refuted" else "no", "yes"])
    for name, printed in (
        ("Latin o added, difference", "+43.0%"),
        ("Latin o added, p", "0.0005"),
        ("Latin natural o-, difference", "+0.2%"),
        ("Latin natural o-, p", "0.40"),
    ):
        out.append([name, printed, "not recomputed", "out of scope", "taken as printed", "no"])
    return out


def write_csv(path, header, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


STEPS = [
    ("pages", "Pages read", "numbered folios only (scripts/vx.py, label_words), so fRos is dropped", "every page"),
    ("unit", "Unit of glyph length", "EVA letters (scripts/t201_205.py:111)", "ch, sh and benched gallows as one"),
    ("braces", "Letters inside {...}", "kept", "kept, deletion run beside"),
    ("apostrophe", "Words with an apostrophe", "dropped", "apostrophe removed"),
    ("tags", "Tags other than <->", "removed, joining", "word break"),
    ("slash_locus", "Loci marked /", "skipped", "read"),
]


def unstated(runs):
    def cells(r):
        return [
            r["label_o_types"],
            f"{r['label_share']:.1%}",
            f"{r['text_share']:.1%}",
            f"{r['difference']:+.1%}",
            f"{r['p']:.4f}",
        ]

    rows = []
    for key, step, code, plan in STEPS:
        rows.append([step, code, plan, FLIPS[key], *cells(runs[f"{key}: {FLIPS[key]}"])])
    none = ["", "", "", "", ""]
    rows += [
        ["Length bin with labels and no text type", "label stays in the label share", "left out of both", "no such bin", *none],
        ["Text type order and seed", "set order, seed 3 (scripts/t201_205.py:102,119)", "sorted, seed 1420", "p only", *none],
        ["Ties in the permutation", ">= with no float slack", ">= less 1e-12", "not varied", *none],
    ]
    return rows


def main():
    out = Path(sys.argv[1])
    runs = {"code": compare(CODE)}
    for step, other in FLIPS.items():
        runs[f"{step}: {other}"] = compare({**CODE, step: other})
    (out / "code.json").write_text(json.dumps(runs, indent=1, sort_keys=True) + "\n")
    write_csv(
        out / "checks.csv",
        ["name", "T203", "recount", "tolerance", "pass", "decides"],
        checks(runs["code"]),
    )
    write_csv(
        out / "unstated.csv",
        ["step", "T203 code", "plan", "other reading run", "label o- types", "label share",
         "text share", "difference", "p"],
        unstated(runs),
    )


main()
