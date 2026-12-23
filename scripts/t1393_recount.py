#!/usr/bin/env python3
"""Recount of T197: share of label and paragraph words starting with o (ZL3b)."""
import csv
import hashlib
import math
import pathlib
import random
import re
import sys

DATA = pathlib.Path.home() / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"
OUT = pathlib.Path(__file__).resolve().parent.parent / "results/t1393"
DRAWS = 10000
LOCUS = re.compile(r"^<f[^.>]+\.\d+[^,>]*,.(.)[^>]*>\s+(.*)$")


def words(text, braces="keep", comma="split", gap="split", unsure="keep", alt="first",
          apostrophe="drop", tilde="split"):
    text = re.sub(r"<[!@%$][^>]*>", "", text)
    text = text.replace("<->", "." if gap == "split" else "")
    text = text.replace("<~>", "." if tilde == "split" else "")
    pick = 0 if alt == "first" else -1
    text = re.sub(r"\[([^\]]*)\]", lambda m: m.group(1).split(":")[pick], text)
    if braces == "delete":
        text = re.sub(r"\{[^}]*\}", "", text)
    text = re.sub(r"[{}']" if apostrophe == "drop" else r"[{}]", "", text)
    text = re.sub(r"@\d+;", "*", text)
    if comma == "join":
        text = text.replace(",", "")
    out = [w for w in re.split(r"[.,\s]+", text) if w]
    if unsure == "drop":
        out = [w for w in out if "?" not in w]
    if unsure == "az":
        out = [w for w in out if re.fullmatch(r"[a-z]+", w)]
    return out


def load(text_types="P", pages="all", **options):
    labels, text = [], []
    for line in DATA.read_text(encoding="latin-1").splitlines():
        match = LOCUS.match(line)
        if not match:
            continue
        kind, body = match.groups()
        if pages == "numbered" and not re.match(r"<f\d+[rv]\d?\.", line):
            continue
        if kind == "L":
            labels += words(body, **options)
        elif kind in text_types:
            text += words(body, **options)
    return labels, text


def load_reviewed(braces):
    """T197's conventions: numbered folios only, [a-z]+ words; braces kept or deleted."""
    labels, text = [], []
    for line in DATA.read_text(encoding="utf-8").splitlines():
        match = re.match(r"<f\d+[rv]\d?\.\d+,[@+*=~&]?([LP])\w?>\s*(.*)", line)
        if not match:
            continue
        kind, body = match.groups()
        body = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", body).replace("<->", ".")
        body = re.sub(r"<[^>]*>", "", body)
        body = re.sub(r"\{([^}]*)\}", r"\1" if braces == "keep" else "", body).replace(",", ".")
        tokens = [w for w in body.split(".") if re.fullmatch(r"[a-z]+", w)]
        (labels if kind == "L" else text).extend(tokens)
    return labels, text


def replay(labels, text):
    """T197's own bootstrap: one Random(1) stream, 200 draws, labels then text."""
    rng = random.Random(1)
    bounds = []
    for tokens in (labels, text):
        starts = [w.startswith("o") for w in tokens]
        draws = sorted(sum(rng.choice(starts) for _ in starts) / len(starts) for _ in range(200))
        bounds += [100 * draws[5], 100 * draws[194]]
    return bounds


def measure(tokens, seed):
    n = len(tokens)
    hits = sum(w.startswith("o") for w in tokens)
    p = hits / n
    rng = random.Random(seed)
    draws = sorted(rng.binomialvariate(n, p) / n for _ in range(DRAWS))
    se = 267.1 * math.sqrt(p * (1 - p) / n) / math.sqrt(DRAWS)
    return {"n": n, "hits": hits, "share": 100 * p, "lo": 100 * draws[int(0.025 * DRAWS)],
            "hi": 100 * draws[int(0.975 * DRAWS)], "se_pp": se}


VARIANTS = [
    ("primary", {}),
    ("braces_deleted", {"braces": "delete"}),
    ("comma_joins", {"comma": "join"}),
    ("gap_joins", {"gap": "join"}),
    ("unsure_dropped", {"unsure": "drop"}),
    ("last_reading", {"alt": "last"}),
    ("text_PCR", {"text_types": "PCR"}),
    ("step_numbered_folios", {"pages": "numbered"}),
    ("step_az_words", {"unsure": "az"}),
    ("step_az_words_apostrophe", {"unsure": "az", "apostrophe": "keep"}),
    ("step_tilde_joins", {"tilde": "join"}),
    ("reviewed_plus_rosettes", {"unsure": "az", "apostrophe": "keep", "tilde": "join"}),
    ("steps_together", {"pages": "numbered", "unsure": "az", "apostrophe": "keep", "tilde": "join"}),
]


# name, T197, column of counts.csv, group, printed decimals
TARGETS = [
    ("label words", "1010", "n", "labels", 0), ("paragraph words", "34737", "n", "text", 0),
    ("label share %", "52.5", "share", "labels", 1), ("text share %", "20.6", "share", "text", 1),
    ("label lo %", "49.5", "lo", "labels", 1), ("label hi %", "55.4", "hi", "labels", 1),
    ("text lo %", "20.2", "lo", "text", 1), ("text hi %", "21.0", "hi", "text", 1),
]


def checks(measured):
    out = [["name", "t197", "recount", "tolerance", "pass"]]
    for name, target, column, group, places in TARGETS:
        m = measured[group]
        value = m[column]
        if column in ("lo", "hi"):
            se_target = m["se_pp"] * math.sqrt(DRAWS / 200)
            tolerance = 4 * math.hypot(se_target, m["se_pp"]) + 0.05
            passed = abs(value - float(target)) <= tolerance
            out.append([name, target, f"{value:.3f}", f"{tolerance:.3f}", int(passed)])
        else:
            passed = f"{value:.{places}f}" == target
            out.append([name, target, f"{value:.{places}f}", "exact", int(passed)])
    a, b = measured["labels"], measured["text"]
    ratio = a["share"] / b["share"]
    out.append(["share ratio", "2.5", f"{ratio:.3f}", "[2.25, 2.75)", int(2.25 <= ratio < 2.75)])
    out.append(["ranges disjoint", "1", int(a["lo"] > b["hi"]), "exact", int(a["lo"] > b["hi"])])
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    loaders = [(name, lambda options=options: load(**options)) for name, options in VARIANTS]
    loaders += [("reviewed_braces_kept", lambda: load_reviewed("keep")),
                ("reviewed_braces_deleted", lambda: load_reviewed("delete"))]
    for name, loader in loaders:
        labels, text = loader()
        a, b = measure(labels, 1393), measure(text, 13930)
        if name == "reviewed_braces_kept":
            with open(OUT / "checks.csv", "w", newline="") as handle:
                csv.writer(handle, lineterminator="\n").writerows(checks({"labels": a, "text": b}))
        for group, m in (("labels", a), ("text", b)):
            rows.append([name, group, m["n"], m["hits"], f"{m['share']:.4f}", f"{m['lo']:.4f}",
                         f"{m['hi']:.4f}", f"{m['se_pp']:.5f}",
                         f"{a['share'] / b['share']:.4f}", int(a["lo"] > b["hi"])])
    with open(OUT / "counts.csv", "w", newline="") as handle:
        out = csv.writer(handle, lineterminator="\n")
        out.writerow("variant group words o_words share lo hi se_pp ratio disjoint".split())
        out.writerows(rows)
    with open(OUT / "replay.csv", "w", newline="") as handle:
        out = csv.writer(handle, lineterminator="\n")
        out.writerow("loader labels_lo labels_hi text_lo text_hi".split())
        for how in ("keep", "delete"):
            bounds = [f"{v:.4f}" for v in replay(*load_reviewed(how))]
            out.writerow([how, *bounds])
            print("replay", how, *bounds)
    print("data sha256", hashlib.sha256(DATA.read_bytes()).hexdigest())
    for row in rows:
        print(*row)


if __name__ == "__main__":
    sys.exit(main())
