"""Recount the eight measures for T046 and T047 (issue #1139).

Usage: t1536_recount.py DL CACHE OUTDIR [NORM]
NORM is the normalization of the ten tested Bibles: NFD (the reviewed code, default) or NFC.
"""
import csv
import html
import json
import math
import random
import re
import statistics
import sys
import unicodedata
from collections import Counter
from pathlib import Path

DL, CACHE, OUT = map(Path, sys.argv[1:4])
NORM = sys.argv[4] if len(sys.argv) > 4 else "NFD"
CAP, PAGE = 20_000, 300
KEYS = ["pair order", "place info", "two-way pairs", "next-symbol bits", "symbols per unit",
        "top-5 share", "next word repeats", "next word one-off"]
TONES = set("\u0300\u0301\u0303\u0309\u0323")


def bible(name, norm="NFC"):
    raw = (DL / "bible" / f"{name}.xml").read_text(encoding="utf-8")
    words = []
    for m in re.finditer(r"<seg(?:\s[^>]*)?>(.*?)</seg>", raw, re.S):
        text = unicodedata.normalize(norm, html.unescape(m[1]).lower())
        cur = ""
        for ch in text + " ":
            if unicodedata.category(ch)[0] in "LM":
                cur += ch
            elif cur:
                words.append(list(cur))
                cur = ""
        if len(words) >= CAP:
            return words[:CAP]
    return words


def without(words, drop):
    return [w for w in ([c for c in w if not drop(c)] for w in words) if w]


def voynich(keep_braced):
    lang, out = {}, {"A": [], "B": []}
    eva = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
    for line in (DL / "ivtff" / "ZL3b-n.txt").read_text(encoding="utf-8").splitlines():
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", line)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?(P\w?)>\s*(.*)", line)
        if not m or m[1] not in lang:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", r"\1" if keep_braced else "", t).replace(",", ".")
        out[lang[m[1]]] += [eva.findall(w) for w in t.split(".") if re.fullmatch(r"[a-z]+", w)]
    return out


def entropy(c):
    n = sum(c.values())
    return -sum(v / n * math.log2(v / n) for v in c.values())


def pair_order(words):
    c = Counter()
    for w in words:
        for i, a in enumerate(w):
            for b in w[i + 1:]:
                if a != b:
                    c[a, b] += 1
    syms = sorted({s for p in c for s in p})
    lead = {s: sum(c[s, t] - c[t, s] for t in syms) for s in syms}
    order = sorted(syms, key=lambda s: -lead[s])

    def good(o):
        rank = {s: i for i, s in enumerate(o)}
        return sum(v for (a, b), v in c.items() if rank[a] < rank[b])

    best, moved = good(order), True
    while moved:
        moved = False
        for s in list(order):
            rest = [x for x in order if x != s]
            for k in range(len(rest) + 1):
                cand = rest[:k] + [s] + rest[k:]
                g = good(cand)
                if g > best:
                    order, best, moved = cand, g, True
    return best / sum(c.values())


def one_apart(a, b):
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    short, long = sorted((a, b), key=len)
    i = 0
    while i < len(short) and short[i] == long[i]:
        i += 1
    return short[i:] == long[i + 1:]


def one_off(words):
    """Returns a function of the seed: observed over random one-apart neighbours."""
    pages = [words[i:i + PAGE] for i in range(0, len(words) - PAGE + 1, PAGE)]
    ids = {}
    coded = [[ids.setdefault(tuple(w), len(ids)) for w in p] for p in pages]
    types = list(ids)
    memo = {}

    def near(a, b):
        k = (a, b)
        if k not in memo:
            memo[k] = one_apart(types[a], types[b])
        return memo[k]

    obs = sum(near(p[j], p[j + 1]) for p in coded for j in range(len(p) - 1))

    def ratio(seed):
        r = random.Random(seed)
        exp = 0
        for p in coded:
            hits = 0
            for j in range(len(p) - 1):
                for _ in range(5):
                    hits += near(p[j], p[r.randrange(len(p))])
            exp += hits / 5
        return obs / exp
    return ratio


def repeats(words):
    keys = ["".join(w) for w in words]
    obs = exp = 0
    for i in range(0, len(keys) - PAGE + 1, PAGE):
        s = keys[i:i + PAGE]
        n = len(s)
        p = sum(v * (v - 1) for v in Counter(s).values()) / (n * (n - 1))
        obs += sum(s[j] == s[j + 1] for j in range(n - 1))
        exp += p * (n - 1)
    return obs / exp


def measures(words):
    words = [w for w in words if w][:CAP]
    uni, big, pos, joint, prev = Counter(), Counter(), Counter(), Counter(), Counter()
    for w in words:
        for i, s in enumerate(w):
            p = "alone" if len(w) == 1 else "first" if i == 0 else "last" if i == len(w) - 1 else "mid"
            uni[s] += 1
            pos[p] += 1
            joint[s, p] += 1
            if i:
                big[w[i - 1], s] += 1
                prev[w[i - 1]] += 1
    n = sum(uni.values())
    keep = {s for s, v in uni.items() if v / n >= 0.005}
    t = Counter((a, b) for w in words for a, b in zip(w, w[1:]) if a != b and a in keep and b in keep)
    both = sum(2 * min(t[a, b], t.get((b, a), 0)) for a, b in list(t) if a < b)
    return {"pair order": pair_order([[s for s in w if s in keep] for w in words]),
            "place info": (entropy(uni) + entropy(pos) - entropy(joint)) / entropy(uni),
            "two-way pairs": both / sum(t.values()),
            "next-symbol bits": entropy(big) - entropy(prev),
            "symbols per unit": sum(map(len, words)) / len(words),
            "top-5 share": sum(v for _, v in uni.most_common(5)) / n,
            "next word repeats": repeats(words),
            "next word one-off": one_off(words)(0)}


cache = json.loads(CACHE.read_text())
ref, voy = cache["ref"], cache["voy"]
tol = {k: 0.15 * (max(m[k] for m in ref.values()) - min(m[k] for m in ref.values())) for k in KEYS}
lo = {k: min(voy["A"][k], voy["B"][k]) - tol[k] for k in KEYS}
hi = {k: max(voy["A"][k], voy["B"][k]) + tol[k] for k in KEYS}

viet = bible("Vietnamese", "NFD")
texts = {n: bible(n, NORM) for n in ["Thai-tok", "Burmese", "Paite", "Chinantec-NT", "Ewe-NT", "Maori", "Cherokee-NT"]}
texts["Vietnamese-tok"] = bible("Vietnamese-tok", "NFD")
texts["Vietnamese, tones dropped"] = without(viet, lambda c: c in TONES)
texts["Vietnamese, all marks dropped"] = without(viet, lambda c: unicodedata.category(c)[0] == "M")
texts["Vietnamese (reference)"] = viet
texts["Chinese-tok (exploratory)"] = bible("Chinese-tok", NORM)
for keep, tag in ((False, ""), (True, " braces kept")):
    for L, w in voynich(keep).items():
        texts[f"Voynich {L}{tag}"] = w
texts["control Latin"] = bible("Latin")
texts["control Hindi"] = bible("Hindi")

plain = bible("Vietnamese-tok", "NFD")
print("Vietnamese-tok words identical to Vietnamese:", plain == viet)

rows = []
for name, words in texts.items():
    m = measures(words)
    ratio = one_off(words[:CAP])
    sd = statistics.stdev(ratio(s) for s in range(200))
    ok = [k for k in KEYS if lo[k] <= m[k] <= hi[k]]
    rows.append({"name": name, **{k: repr(m[k]) for k in KEYS}, "one-off sd": repr(sd),
                 "agrees": len(ok), "fails": ";".join(k for k in KEYS if k not in ok)})
    print("done", name, len(words), len(ok), file=sys.stderr, flush=True)

for label, cached, mine in [("Voynich A", voy["A"], "Voynich A"), ("Voynich B", voy["B"], "Voynich B"),
                            ("Vietnamese", ref["Vietnamese"], "Vietnamese (reference)"),
                            ("Latin", ref["Latin"], "control Latin"), ("Hindi", ref["Hindi"], "control Hindi")]:
    row = next(r for r in rows if r["name"] == mine)
    worst = max(abs(float(row[k]) - cached[k]) for k in KEYS)
    print(f"control {label}: max difference from cache {worst:.3g}")

timm = [k for k in KEYS if lo[k] <= ref["Timm generator"][k] <= hi[k]]
print(f"control Timm: {len(timm)}/8")
print("references:", len(ref))
for k in KEYS:
    print(f"range {k}: {lo[k]:.6f} {hi[k]:.6f}")

OUT.mkdir(parents=True, exist_ok=True)
with open(OUT / "recount.csv", "w", newline="") as f:
    w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
