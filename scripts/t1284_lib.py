"""T1284: readers and the positional template test. Plan: results/t1284/plan.md."""
import random, re, xml.etree.ElementTree as ET
from pathlib import Path

PERMS, LEVEL, MINLINES = 20000, .01, 6
PAGE = re.compile(r"^<(f\w+)>\s*(.*)$")
LOCUS = re.compile(r"^<(f\w+)\.\d+,[@+*=&~/!](\w\w)[^>]*>\s*(.*)$")


def words_of(text):
    text = re.sub(r"<![^>]*>", "", text)
    text = re.sub(r"<->|<~>", ".", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"[{}'\s]", "", text)
    return [w for w in re.split(r"[.,]", text) if w]


def ivtff(path):
    """Pages in file order: name, variables, paragraph lines as (starts a paragraph, words)."""
    pages = {}
    for raw in Path(path).read_text(encoding="utf-8", errors="strict").splitlines():
        if m := LOCUS.match(raw):
            name, kind, text = m.groups()
            if kind[0] == "P": pages[name]["lines"].append(("<%>" in text, words_of(text)))
        elif m := PAGE.match(raw):
            pages[m[1]] = {"name": m[1], "var": dict(re.findall(r"\$(\w)=(\w+)", m[2])), "lines": []}
    return list(pages.values())


def unit(name, lines):
    """A page as its kept lines (relative height, words); heights count every line, dropped ones included."""
    n = len(lines)
    return name, [(i / n, ws) for i, (first, ws) in enumerate(lines, 1) if not first]


def voynich_sets(path):
    pages = [p for p in ivtff(path) if p["var"].get("L") == "A" and len(p["lines"]) >= MINLINES]
    herbal = [unit(p["name"], p["lines"]) for p in pages if p["var"].get("I") == "H"]
    other = [unit(p["name"], p["lines"]) for p in pages if p["var"].get("I") != "H"]
    return herbal, other


def macer(path):
    notices = {}
    with open(path, encoding="utf-8") as fh:
        next(fh)
        for row in fh:
            f = row.rstrip("\n").split("\t")
            text = f[-1].casefold().replace("j", "i").replace("v", "u")
            notices.setdefault(f[0], []).append(re.findall(r"[a-z]+", text))
    return [unit(k, [(i == 0, ws) for i, ws in enumerate(v)]) for k, v in notices.items() if len(v) >= MINLINES]


def dioscorides(path, width=10):
    ns = "{http://www.tei-c.org/ns/1.0}"

    def chapter(e): return e.tag == ns + "div" and e.get("subtype") == "chapter"

    def inner(e, out):
        out.append(e.text or "")
        for c in e:
            if c.tag not in (ns + "note", ns + "head") and not chapter(c): inner(c, out)
            out.append(c.tail or "")

    units = []
    for k, ch in enumerate(e for e in ET.parse(path).getroot().find(f".//{ns}body").iter() if chapter(e)):
        out = []
        inner(ch, out)
        ws = re.findall(r"[^\W\d_]+", "".join(out).lower())
        lines = [(i == 0, ws[i:i + width]) for i in range(0, len(ws), width)]
        if len(lines) >= MINLINES: units.append(unit(str(k), lines))
    return units


def bh(ps, m):
    """Adjusted p-values in the order of ps."""
    order = sorted(range(m), key=lambda i: ps[i])
    adj, low = [0.] * m, 1.
    for rank in range(m, 0, -1):
        i = order[rank - 1]
        low = min(low, ps[i] * m / rank)
        adj[i] = low
    return adj


def variance(total, square, n): return square / n - (total / n) ** 2


def test(pages, seed):
    """One row per tested type: (word, pages with it, occurrences, variance, hits, p, adjusted p)."""
    need = -(-len(pages) // 5)
    on = {}
    for k, (_, lines) in enumerate(pages):
        for _, ws in lines:
            for w in ws:
                if "?" not in w: on.setdefault(w, set()).add(k)
    types = sorted(w for w, s in on.items() if len(s) >= need)
    m = len(types)
    kid = {w: i for i, w in enumerate(types)}
    count, total, square = [0] * m, [0.] * m, [0.] * m
    slots = []
    for _, lines in pages:
        heights, ids = [], []
        for h, ws in lines:
            for w in ws:
                heights.append(h)
                if w in kid:
                    i = kid[w]
                    ids.append(i)
                    count[i] += 1; total[i] += h; square[i] += h * h
        if ids: slots.append((heights, ids))
    seen = [variance(total[i], square[i], count[i]) for i in range(m)]
    hits = [0] * m
    rng = random.Random(seed)
    for _ in range(PERMS):
        total, square = [0.] * m, [0.] * m
        for heights, ids in slots:
            # places for the tested tokens only: the same law as permuting every word of the page
            for i, h in zip(ids, rng.sample(heights, len(ids))):
                total[i] += h; square[i] += h * h
        for i in range(m):
            if variance(total[i], square[i], count[i]) <= seen[i] + 1e-12: hits[i] += 1
    ps = [(1 + x) / (PERMS + 1) for x in hits]
    adj = bh(ps, m)
    return [(w, len(on[w]), count[i], seen[i], hits[i], ps[i], adj[i]) for i, w in enumerate(types)]


def templates(rows): return [r for r in rows if r[6] < LEVEL]


def plant(pages, seed, word="PLANT"):
    rng = random.Random(seed)
    can = [k for k, (_, lines) in enumerate(pages) if any(ws for _, ws in lines)]
    picked = set(rng.sample(can, round(.3 * len(pages))))
    height = rng.uniform(.2, .9)
    out = []
    for k, (name, lines) in enumerate(pages):
        lines = [(h, list(ws)) for h, ws in lines]
        if k in picked:
            _, ws = min((x for x in lines if x[1]), key=lambda x: abs(x[0] - height))
            ws[rng.randrange(len(ws))] = word
        out.append((name, lines))
    return out, height
