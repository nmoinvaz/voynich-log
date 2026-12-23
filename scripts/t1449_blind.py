"""Blind first pass for the recount of T118 and T121."""
import json, math, random, re, sys
from collections import Counter
from pathlib import Path

HOME = Path.home()
VERS = HOME / "Source/voynich-research/research/2026-11-18-opcheor-paralleles/latin/vers.tsv"
HYMNS = HOME / "Source/voynich-log/dl/verse/hymni.html"
ZL = HOME / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"


def words(s):
    return re.findall(r"[^\W\d_]+", s.lower())


def macer():
    paras = {}
    rows = VERS.read_text(encoding="utf-8").splitlines()
    head = rows[0].split("\t")
    n, t = head.index("notice"), head.index("texte_edite")
    for r in rows[1:]:
        c = r.split("\t")
        w = words(c[t])
        if w:
            paras.setdefault(c[n], []).append(w)
    return list(paras.values())


def cuts(paras):
    ws = [w for p in paras for l in p for w in l]
    lines = [ws[i:i + 8] for i in range(0, len(ws), 8)]
    return [lines[i:i + 30] for i in range(0, len(lines), 30)]


def hymn_lines():
    s = HYMNS.read_bytes().decode("latin-1")
    s = s[s.index("<A name=Veni>") - 20:]
    s = s[:s.rindex("<CENTER><TABLE")]
    s = re.sub(r"(?is)<font size=5>.*?</font>", "\n", s)
    s = re.sub(r"(?is)<i>.*?</i>", "\n", s)
    s = re.sub(r"(?i)<br>|<p>", "\n", s)
    s = re.sub(r"<[^>]*>", "", s)
    return [w for w in map(words, s.split("\n")) if w]


def voynich(delete_braces):
    pages, lang, page = {}, {}, None
    for line in ZL.read_text(encoding="latin-1").splitlines():
        m = re.match(r"<(f[^.>]+)>\s*<!(.*)>", line)
        if m:
            page = m[1]
            v = re.search(r"\$L=(\w)", m[2])
            lang[page] = v[1] if v else None
            continue
        m = re.match(r"<(f[^.>]+)\.[^,]+,.(\w)\w*>\s*(.*)", line)
        if not m or m[2] != "P":
            continue
        t = re.sub(r"<[^>]*>", ".", m[3].replace("<->", "."))
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
        t = re.sub(r"@\d+;", "", t)
        t = re.sub(r"\{[^}]*\}", "", t) if delete_braces else re.sub(r"[{}]", "", t)
        w = [x for x in re.split(r"[.,\s]+", t) if x and "?" not in x]
        if w:
            pages.setdefault(m[1], []).append(w)
    return {k: [p for f, p in pages.items() if lang.get(f) == k] for k in "AB"}


def info(paras, end):
    joint = Counter()
    for p in paras:
        for l in p:
            for i, w in enumerate(l):
                joint[w[end], 0 if i == 0 else 2 if i == len(l) - 1 else 1] += 1
    sym = Counter()
    for (s, _), v in joint.items():
        sym[s] += v
    return mi_counts(joint) / entropy(sym)


def entropy(c):
    n = sum(c.values())
    return -sum(v / n * math.log2(v / n) for v in c.values())


def mi_counts(joint):
    a, b = Counter(), Counter()
    for (x, y), v in joint.items():
        a[x] += v
        b[y] += v
    return entropy(a) + entropy(b) - entropy(joint)


def excess(pairs, rng, shuffles):
    xs = [a for a, _ in pairs]
    ys = [b for _, b in pairs]
    real = mi_counts(Counter(zip(xs, ys)))
    tot = 0.0
    for _ in range(shuffles):
        rng.shuffle(ys)
        tot += mi_counts(Counter(zip(xs, ys)))
    return real - tot / shuffles


def pair_sets(paras):
    within, across = [], []
    for p in paras:
        for l in p:
            within += [(a[-1], b[0]) for a, b in zip(l, l[1:])]
        across += [(a[-1][-1], b[0][0]) for a, b in zip(p, p[1:])]
    return within, across


def kept(paras, seed, subs=20, shuffles=100):
    rng = random.Random(seed)
    within, across = pair_sets(paras)
    a = excess(across, rng, shuffles)
    w = sum(excess(rng.sample(within, len(across)), rng, shuffles) for _ in range(subs)) / subs
    return dict(pairs=len(across), within_pairs=len(within), across_excess=a,
                within_excess=w, kept=a / w)


def near(pages):
    n = 0
    for p in pages:
        s = [set(l) for l in p]
        for i in range(len(s)):
            for j in range(i + 1, len(s)):
                n += 2 * len(s[i] & s[j]) >= len(s[i] | s[j])
    return n


def refrain(pages, seed, draws=100):
    rng = random.Random(seed)
    real = near(pages)
    out = []
    for _ in range(draws):
        sh = []
        for p in pages:
            ws = [w for l in p for w in l]
            rng.shuffle(ws)
            it = iter(ws)
            sh.append([[next(it) for _ in l] for l in p])
        out.append(near(sh))
    mean = sum(out) / draws
    sd = math.sqrt(sum((x - mean) ** 2 for x in out) / (draws - 1))
    hits = sum(x >= real for x in out)
    return dict(real=real, mean=mean, sd=sd, ratio=real / mean if mean else 0.0,
                hits=hits, p=(1 + hits) / (1 + draws), draws=draws)


def main():
    out = {}
    m = macer()
    for name, paras in (("verse", m), ("cuts", cuts(m))):
        out[name] = dict(lines=sum(len(p) for p in paras), words=sum(len(l) for p in paras for l in p),
                         first=info(paras, 0), last=info(paras, -1), **kept(paras, 1449))
    h = hymn_lines()
    sets = {"hymns": [h[i:i + 30] for i in range(0, len(h), 30)]}
    for label, dele in (("kept", False), ("deleted", True)):
        v = voynich(dele)
        sets["A " + label], sets["B " + label] = v["A"], v["B"]
    out["hymn_lines"] = len(h)
    for name, pages in sets.items():
        out[name] = refrain(pages, 1449)
        out[name].update(pages=len(pages), lines=sum(map(len, pages)))
    json.dump(out, sys.stdout, indent=1)
    print()


main()
