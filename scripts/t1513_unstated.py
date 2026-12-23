"""One-at-a-time changes to T247's conventions. Usage: t1513_unstated.py DL TIMM OUTDIR"""
import csv, html, math, re, sys, unicodedata
from collections import Counter
from t1513_blind import huffman, pearson, ranks

DL, TIMM, OUT = sys.argv[1:4]
EVA = r"cth|ckh|cph|cfh|ch|sh|[a-z]"

def voynich(o):
    out, lang = {"A": [], "B": []}, {}
    unit = re.compile(o["units"])
    locus = r"P\w?" if o["paragraphs"] else r"\w+"
    for raw in open(DL + "/ivtff/" + o["file"], encoding="utf-8", errors="replace"):
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            lang[head[1]] = head[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?" + locus + r">\s*(.*)", raw)
        if not m or m[1] not in lang:
            continue
        pick = r"\2" if o["second"] else r"\1"
        t = re.sub(r"\[([^:\]]*):?([^:\]]*)[^\]]*\]", pick, m[2]).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", r"\1" if o["braces"] else "", t)
        t = t.replace(",", "." if o["comma"] else "")
        out[lang[m[1]]] += [tuple(unit.findall(w)) for w in t.split(".") if re.fullmatch("[a-z]+", w)]
    return out

def latin(plain):
    text = open(DL + "/bible/Latin.xml", encoding="utf-8").read()
    words = []
    for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", text, re.S):
        if plain:
            words += re.findall(r"[^\W\d_]+", seg.lower())
        else:
            low = unicodedata.normalize("NFC", html.unescape(seg).lower())
            words += "".join(c if unicodedata.category(c)[0] in "LM" else " " for c in low).split()
    return words

def ranks_low(v):
    s = sorted(v)
    first = {}
    for i, x in enumerate(s):
        first.setdefault(x, i)
    return [first[x] for x in v]

def measure(tokens, o):
    count = Counter(tokens)
    kept = [w for w, n in count.items() if n >= 3]
    have = set(kept)
    if o["prefix_of"]:
        heads = {w[:i] for w in kept for i in range(1, len(w))}
        p1 = sum(w in heads for w in kept)
    else:
        p1 = sum(any(w[:i] in have for i in range(1, len(w))) for w in kept)
    r = ranks_low if o["low_ranks"] else ranks
    rho = pearson(r([len(w) for w in kept]), r([math.log(count[w]) for w in kept]))
    if o["kept_only"]:
        tokens = [w for w in tokens if count[w] >= 3]
        count = Counter(tokens)
    n = len(tokens)
    h = -sum(v / n * math.log2(v / n) for v in count.values())
    k = len({u for w in tokens for u in w})
    return (str(len(kept)), f"{100*p1/len(kept):.1f}", f"{rho:.2f}",
            f"{h / (sum(map(len, tokens)) / n * math.log2(k)):.2f}", str(k))

BASE = dict(units=EVA, paragraphs=True, second=False, braces=True, comma=True, prefix_of=False,
            low_ranks=False, kept_only=False, source="60000", ties=False, start=0, file="ZL3b-n.txt", plain=False)
CHANGES = [
    ("transliteration", "ZL3b-n", "IT2a-n", {"file": "IT2a-n.txt"}),
    ("Latin word rule", "NFC, entities decoded, runs of letters and marks", "no normalization, runs of \\w letters", {"plain": True}),
    ("P1 direction", "has a proper prefix that is a type", "is a proper prefix of a type", {"prefix_of": True}),
    ("P3 and alphabet population", "all tokens", "tokens of types used 3+ times", {"kept_only": True}),
    ("Voynich loci", "paragraph loci", "every locus", {"paragraphs": False}),
    ("glyph units", "cth ckh cph cfh ch sh as one unit", "single EVA letters", {"units": "[a-z]"}),
    ("brace letters", "kept", "deleted", {"braces": False}),
    ("uncertain space (comma)", "word break", "joined", {"comma": False}),
    ("alternative readings", "first", "second", {"second": True}),
    ("Huffman word frequencies", "first 60000 Latin words", "whole Latin Bible", {"source": "all"}),
    ("Huffman word frequencies (sample)", "first 60000 Latin words", "the equal-count sample", {"source": "sample"}),
    ("Huffman tie order", "first occurrence", "alphabetical", {"ties": True}),
    ("Latin sample start", "first word", "word 10000", {"start": 10000}),
    ("rank ties", "average rank", "lowest rank", {"low_ranks": True}),
]

bibles = {p: latin(p) for p in (False, True)}
timm = [tuple(re.findall(EVA, "".join(re.findall(EVA, w)))) for line in open(TIMM, encoding="utf-8")
        if not line.startswith("#") for w in line.split()]

def run(o):
    out = {}
    bible = bibles[o["plain"]]
    timm_u = timm if o["units"] == EVA else [tuple("".join(w)) for w in timm]
    for L, ws in voynich(o).items():
        n = len(ws)
        lat = bible[o["start"]:o["start"] + n]
        src = {"60000": bible[:60000], "all": bible, "sample": lat}[o["source"]]
        if o["ties"]:
            freq = Counter(src)
            src = [w for w in sorted(freq) for _ in range(freq[w])]
        code = huffman(src)
        for name, t in (("Huffman", [tuple(code.get(w, "")) for w in lat]),
                        ("Latin", [tuple(w) for w in lat]), ("Timm", timm_u[:n]), ("Voynich", ws)):
            out[f"{name} {L}"] = measure(t, o)
    return out

base = run(BASE)
with open(OUT + "/values.csv") as f:
    for r in csv.DictReader(f):
        if r["loader"] == "braces_kept":
            got = tuple(r[x] for x in ("types", "p1", "rho", "eff", "alphabet"))
            assert base[r["text"]] == got, (r["text"], base[r["text"]], got)
with open(OUT + "/unstated.csv", "w", newline="") as f:
    out = csv.writer(f, lineterminator="\n")
    out.writerow(["step", "t247_code", "alternative", "values_changed_of_40", "calls_changed", "effect"])
    for step, used, alt, change in CHANGES:
        new = run(BASE | change)
        diffs = [(t, f, a, b) for t in base
                 for f, a, b in zip(("types", "P1", "rho", "eff", "alphabet"), base[t], new[t]) if a != b]
        calls = []
        for L in "AB":
            def call(v):
                p1, rho = float(v[f"Voynich {L}"][1]), float(v[f"Voynich {L}"][2])
                if p1 <= float(v[f"Huffman {L}"][1]) + 5 and rho <= -0.5:
                    return "Huffman-like"
                return "refuted" if p1 >= 20 else "neither"
            if call(new) != call(base):
                calls.append(f"{L} {call(new)}")
        effect = "; ".join(f"{t} {f} {a}->{b}" for t, f, a, b in diffs if t.startswith("Voynich"))
        out.writerow([step, used, alt, len(diffs), " ".join(calls) or "none", effect or "no Voynich value"])
    out.writerow(["equal-count Timm sample", "whole file when shorter than N (10832 words)", "none available",
                  "", "", "Timm A and B rows are the same text"])
