"""Blind recount of T340: verbose-Latin control of the N1c null screen. Standard library only."""
import math, random, re, sys, xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

DL = Path.home() / "Source/voynich-log/dl"
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|[a-z]")

def voynich():
    lang, paras, cur = None, {"A": [], "B": []}, None
    for raw in (DL / "ivtff/ZL3b-n.txt").read_text(encoding="utf-8", errors="replace").splitlines():
        head = re.match(r"<f\w+>\s+<!(.*)>", raw)
        if head:
            m = re.search(r"\$L=(\w)", head.group(1))
            lang, cur = (m.group(1) if m else None), None
            continue
        m = re.match(r"<f\w+\.\d+,.(\w)\w*(?:;\w)?>\s+(.*)", raw)
        if not m or m.group(1) != "P" or lang not in paras:
            continue
        text = m.group(2)
        start, end = "<%>" in text, "<$>" in text
        text = re.sub(r"<->|<~>", ".", text)
        text = re.sub(r"<[^>]*>", "", text).replace("{", "").replace("}", "")
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        words = [tuple(GLYPH.findall(w)) for w in re.split(r"[.,\s]+", text) if w and "?" not in w]
        words = [w for w in words if w]
        if start or cur is None:
            cur = []
            paras[lang].append(cur)
        if words:
            cur.append(words)
        if end:
            cur = None
    return {k: [p for p in v if p] for k, v in paras.items()}

def pliny():
    path = next((DL / "pliny").glob("*.xml"))
    words = []
    def walk(e):
        if e.tag.split("}")[-1] != "note":
            if e.text:
                words.append(e.text)
            for c in e:
                walk(c)
                if c.tail:
                    words.append(c.tail)
    books = {e.get("n"): e for e in ET.parse(path).iter() if e.get("subtype") == "book"}
    for n in range(20, 28):
        walk(books[str(n)])
        words.append(" ")
    return re.findall(r"[a-z]+", "".join(words).lower())

def pour(paras, words, off):
    i, out = off, []
    for p in paras:
        q = []
        for line in p:
            q.append([words[(i + k) % len(words)] for k in range(len(line))])
            i += len(line)
        out.append(q)
    return out

def merges(paras, n=100):
    types = Counter(w for p in paras for l in p for w in l)
    seqs = [([g for g in w], c) for w, c in sorted(types.items())]
    for _ in range(n):
        pairs = Counter()
        for s, c in seqs:
            for a, b in zip(s, s[1:]):
                pairs[a, b] += c
        best = min(pairs, key=lambda k: (-pairs[k], k))
        joined = best[0] + " " + best[1]
        for j, (s, c) in enumerate(seqs):
            if best[0] in s:
                t, i = [], 0
                while i < len(s):
                    if i + 1 < len(s) and (s[i], s[i + 1]) == best:
                        t.append(joined); i += 2
                    else:
                        t.append(s[i]); i += 1
                seqs[j] = (t, c)
    units = Counter()
    for s, c in seqs:
        for u in s:
            units[u] += c
    return sorted(units, key=lambda u: (-units[u], u))

def verbose(layout, units, seed):
    letters = Counter(ch for p in layout for l in p for w in l for ch in w)
    letters = sorted(letters, key=lambda c: (-letters[c], c))
    rng, order = random.Random(seed), []
    for i in range(0, len(units), 3):
        band = units[i:i + 3]
        rng.shuffle(band)
        order += band
    code = {c: tuple(order[i].split(" ")) for i, c in enumerate(letters)}
    return [[[tuple(g for ch in w for g in code[ch]) for w in l] for l in p] for p in layout]

def screen(paras):
    vocab = {g for p in paras for l in p for w in l for g in w}
    V = len(vocab)
    lc, lm, rc, rm, ac, am = ([Counter(), Counter()] for _ in range(6))
    ln, rn, an = ([Counter(), Counter()] for _ in range(3))
    lN, rN, aN = [0, 0], [0, 0], [0, 0]
    for i, p in enumerate(paras):
        f = i % 2
        for line in p:
            for k in range(len(line) - 1):
                x, y = line[k][-1], line[k + 1][0]
                if k + 1 <= len(line) - 2:
                    F = line[k + 1][0]
                    lc[f][F, x] += 1; ln[f][F] += 1; lm[f][x] += 1; lN[f] += 1
                if k >= 1:
                    L = line[k][-1]
                    rc[f][L, y] += 1; rn[f][L] += 1; rm[f][y] += 1; rN[f] += 1
                ac[f][x, y] += 1; an[f][x] += 1; am[f][y] += 1; aN[f] += 1
    stat = {}
    for i, p in enumerate(paras):
        f = 1 - i % 2
        for line in p:
            for k in range(1, len(line) - 1):
                t = line[k]
                x, y, F, L = line[k - 1][-1], line[k + 1][0], t[0], t[-1]
                sL = math.log((lm[f][x] + .5) / (lN[f] + .5 * V) / ((lc[f][F, x] + .5) / (ln[f][F] + .5 * V)))
                sB = math.log((ac[f][x, y] + .5) / (an[f][x] + .5 * V) / ((am[f][y] + .5) / (aN[f] + .5 * V)))
                sR = math.log((rm[f][y] + .5) / (rN[f] + .5 * V) / ((rc[f][L, y] + .5) / (rn[f][L] + .5 * V)))
                s = stat.setdefault(t, [0, 0.0, 0.0, 0.0])
                s[0] += 1; s[1] += sL; s[2] += sB; s[3] += sR
    testable = {t: s for t, s in stat.items() if s[0] >= 10}
    flags = sorted(t for t, s in testable.items() if sum(s[1:]) >= 10 and min(s[1:]) > 0)
    return len(testable), flags, stat

def plant(paras, seed, rate=.05):
    types = Counter(w for p in paras for l in p for w in l)
    pool = sorted(t for t, c in types.items() if 5 <= c <= 15 and 4 <= len(t) <= 6)
    nulls = random.Random(4242).sample(pool, 4)
    rng = random.Random(seed)
    gaps = [(i, j, k) for i, p in enumerate(paras) for j, l in enumerate(p) for k in range(1, len(l))]
    N = sum(types.values())
    pick = {g: nulls[rng.randrange(4)] for g in rng.sample(gaps, round(rate * N / (1 - rate)))}
    out = []
    for i, p in enumerate(paras):
        q = []
        for j, l in enumerate(p):
            new = []
            for k, w in enumerate(l):
                if (i, j, k) in pick:
                    new.append(pick[i, j, k])
                new.append(w)
            q.append(new)
        out.append(q)
    return out, nulls

def show(flags):
    return " ".join("".join(t) for t in flags) or "-"

def main():
    V, latin = voynich(), pliny()
    print("latin_words", len(latin))
    for lang, off in (("A", 80000), ("B", 100000)):
        paras = V[lang]
        print(lang, "paras", len(paras), "lines", sum(map(len, paras)), "tokens", sum(len(l) for p in paras for l in p))
        units = merges(paras)
        layout = pour(paras, latin, off)
        for seed in (1, 2):
            n, flags, _ = screen(verbose(layout, units, seed))
            print(lang, "verbose", seed, n, len(flags), show(flags))
        plain = (20000, 0) if lang == "A" else (40000, 60000)
        for name, o in zip(("fresh", "n1b"), plain):
            n, flags, _ = screen([[[tuple(w) for w in l] for l in p] for p in pour(paras, latin, o)])
            print(lang, "plain", name, n, len(flags), show(flags))
        n, flags, _ = screen(paras)
        print(lang, "voynich", n, len(flags), show(flags))
        hit = 0
        for seed in (21, 22, 23):
            text, nulls = plant(paras, seed)
            n, flags, _ = screen(text)
            got = [t for t in flags if t in nulls]
            hit += len(got)
            print(lang, "plant", seed, n, len(got), len(flags) - len(got), show(flags))
        print(lang, "positives", hit, 12)

if __name__ == "__main__":
    main()
