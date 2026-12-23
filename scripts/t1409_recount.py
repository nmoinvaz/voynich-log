#!/usr/bin/env python3
"""Recount of T082 and T083 from their reports and task rows."""
import json
import math
import os
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

DATA = Path(os.path.expanduser("~/Source/voynich-log/dl/ivtff/ZL3b-n.txt"))

PRIMARY = dict(braces="keep", qmark="drop", comma="break", arrow="break")
LOADERS = {
    "primary": {},
    "braces_deleted": {"braces": "delete"},
    "qmark_kept": {"qmark": "keep"},
    "comma_joins": {"comma": "join"},
    "arrow_deleted": {"arrow": "join"},
}


def words_of(text, braces, qmark, comma, arrow):
    text = re.sub(r"<!.*?>", "", text)
    text = re.sub(r"<[-~]>", "." if arrow == "break" else "", text)
    text = re.sub(r"<[^>]*>", "", text)
    while True:
        text, n = re.subn(r"\[([^\[\]:]*):[^\[\]]*\]", r"\1", text)
        if not n:
            break
    if braces == "delete":
        text = re.sub(r"\{[^}]*\}", "", text)
    text = text.replace("{", "").replace("}", "")
    text = re.sub(r"@\d+;", "*", text)
    if comma == "join":
        text = text.replace(",", "")
    words = [w for w in re.split(r"[.,\s]+", text) if w]
    if qmark == "drop":
        words = [w for w in words if "?" not in w]
    return words


def load(**opts):
    """Pages in file order as (folio, illustration, language, words)."""
    pages = []
    for line in DATA.read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            continue
        head = re.match(r"<([^.,>]+)>\s*(<!.*>)?\s*$", line)
        if head:
            variables = dict(re.findall(r"\$(\w)=(\w+)", head.group(2) or ""))
            pages.append((head.group(1), variables.get("I"), variables.get("L"), []))
            continue
        locus = re.match(r"<([^.>]+)\.[^>]*>\s+(.*)$", line)
        if locus:
            if not pages or pages[-1][0] != locus.group(1):
                sys.exit(f"locus outside its page: {line}")
            pages[-1][3].extend(words_of(locus.group(2), **opts))
        elif line.strip():
            sys.exit(f"unparsed line: {line}")
    return pages


def overlap(a, b):
    ca, cb = Counter(a), Counter(b)
    return sum(min(Fraction(ca[w], len(a)), Fraction(cb[w], len(b))) for w in ca)


def t082(pages):
    herbal = {k: [w for _, i, l, ws in pages if i == "H" and l == k for w in ws] for k in "AB"}
    a, b = herbal["A"], herbal["B"]
    half = len(a) // 2
    halves = {
        "midpoint": (a[:half], a[half : 2 * half]),
        "half_vs_rest": (a[:half], a[half:]),
        "2500_vs_rest": (a[:2500], a[2500:]),
        "2500_first_last": (a[:2500], a[-2500:]),
    }
    return {
        "tokens_a": len(a),
        "tokens_b": len(b),
        "overlap_ab": float(overlap(a[:2500], b[:2500])) * 100,
        "overlap_halves": {k: float(overlap(x, y)) * 100 for k, (x, y) in halves.items()},
    }


def bscore(words):
    dy = sum(w.endswith("dy") for w in words)
    chsh = sum(w.startswith(("ch", "sh")) and ("or" in w or "ol" in w) for w in words)
    return Fraction(dy - chsh, len(words))


def em(xs, mu):
    n = len(xs)
    mean = sum(xs) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in xs) / n)
    w, mu, s = [0.5, 0.5], list(mu), [sd, sd]
    last = -math.inf
    for passes in range(1, 10001):
        resp, ll = [], 0.0
        for x in xs:
            p = [
                w[k] / (s[k] * math.sqrt(2 * math.pi)) * math.exp(-0.5 * ((x - mu[k]) / s[k]) ** 2)
                for k in (0, 1)
            ]
            t = p[0] + p[1]
            ll += math.log(t)
            resp.append((p[0] / t, p[1] / t))
        if ll - last < 1e-12:
            break
        last = ll
        for k in (0, 1):
            nk = sum(r[k] for r in resp)
            w[k] = nk / n
            mu[k] = sum(r[k] * x for r, x in zip(resp, xs)) / nk
            s[k] = math.sqrt(sum(r[k] * (x - mu[k]) ** 2 for r, x in zip(resp, xs)) / nk)
    comps = sorted(zip(mu, s, w))
    d = math.sqrt(2) * abs(comps[0][0] - comps[1][0]) / math.hypot(comps[0][1], comps[1][1])
    return {"loglik": ll, "passes": passes, "components": comps, "D": d}


def t083(pages):
    scored = [(f, l or "U", bscore(ws)) for f, _, l, ws in pages if len(ws) >= 50]
    xs = [float(s) for _, _, s in scored]
    ordered = sorted(xs)
    n = len(xs)
    mean = sum(xs) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in xs) / n)
    starts = {
        "minmax": (ordered[0], ordered[-1]),
        "quartiles": (ordered[n // 4], ordered[3 * n // 4]),
        "mean_sd": (mean - sd, mean + sd),
    }
    fits = {k: em(xs, v) for k, v in starts.items()}
    hist = {k: [0] * 15 for k in "ABU"}
    for _, lang, s in scored:
        i = math.floor((s + Fraction(1, 4)) * 20)
        if not 0 <= i < 15:
            sys.exit(f"score outside the bins: {float(s)}")
        hist[lang][i] += 1
    band = {k: sum(hist[k][6:8]) for k in "ABU"}
    mixed = [i for i in range(15) if hist["A"][i] and hist["B"][i]]
    return {
        "pages": n,
        "best": max(fits, key=lambda k: fits[k]["loglik"]),
        "fits": fits,
        "hist": hist,
        "band": band,
        "mixed_bins": [round(-0.25 + 0.05 * i, 2) for i in mixed],
    }


def main():
    out = {}
    for name, change in LOADERS.items():
        pages = load(**(PRIMARY | change))
        out[name] = {"t082": t082(pages), "t083": t083(pages)}
    json.dump(out, sys.stdout, indent=1, sort_keys=True)
    print()


if __name__ == "__main__":
    main()
