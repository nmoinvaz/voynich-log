#!/usr/bin/env python3
"""Blind recount of T197: share of label and paragraph words starting with o (ZL3b)."""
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


def words(text, braces="keep", comma="split", gap="split", unsure="keep", alt="first"):
    text = re.sub(r"<!.*?>|<%>|<\$>", "", text)
    text = re.sub(r"<[-~]>", "." if gap == "split" else "", text)
    pick = 0 if alt == "first" else -1
    text = re.sub(r"\[([^\]]*)\]", lambda m: m.group(1).split(":")[pick], text)
    if braces == "delete":
        text = re.sub(r"\{[^}]*\}", "", text)
    text = re.sub(r"[{}']", "", text)
    text = re.sub(r"@\d+;", "*", text)
    if comma == "join":
        text = text.replace(",", "")
    out = [w for w in re.split(r"[.,\s]+", text) if w]
    if unsure == "drop":
        out = [w for w in out if "?" not in w]
    return out


def load(text_types="P", **options):
    labels, text = [], []
    for line in DATA.read_text(encoding="latin-1").splitlines():
        match = LOCUS.match(line)
        if not match:
            continue
        kind, body = match.groups()
        if kind == "L":
            labels += words(body, **options)
        elif kind in text_types:
            text += words(body, **options)
    return labels, text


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
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for name, options in VARIANTS:
        labels, text = load(**options)
        a, b = measure(labels, 1393), measure(text, 13930)
        for group, m in (("labels", a), ("text", b)):
            rows.append([name, group, m["n"], m["hits"], f"{m['share']:.4f}", f"{m['lo']:.4f}",
                         f"{m['hi']:.4f}", f"{m['se_pp']:.5f}",
                         f"{a['share'] / b['share']:.4f}", int(a["lo"] > b["hi"])])
    with open(OUT / "counts.csv", "w", newline="") as handle:
        out = csv.writer(handle, lineterminator="\n")
        out.writerow("variant group words o_words share lo hi se_pp ratio disjoint".split())
        out.writerows(rows)
    print("data sha256", hashlib.sha256(DATA.read_bytes()).hexdigest())
    for row in rows:
        print(*row)


if __name__ == "__main__":
    sys.exit(main())
