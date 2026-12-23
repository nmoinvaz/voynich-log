import math
import re
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path.home() / "Source/voynich-log/dl/ivtff"
FILES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt", "GC": "GC2a-n.txt"}
PAIRS = {("y", "o"), ("y", "d"), ("o", "q"), ("d", "q"), ("s", "q"), ("q", "ch"), ("q", "sh")}
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")


def load(name):
    """Paragraph-text lines of A and B pages, in file order."""
    lines, meta = [], {}
    for raw in (DATA / FILES[name]).read_text(encoding="latin-1").splitlines():
        head = re.match(r"<(f[^.>]+)>\s*(.*)", raw)
        if head:
            meta[head[1]] = dict(re.findall(r"\$(\w)=(\w+)", head[2]))
            continue
        loc = re.match(r"<(f[^.>]+)\.(\w+),(.)(\w)(\w)>\s*(.*)", raw)
        if not loc or loc[4] != "P":
            continue
        page, num, text = loc[1], loc[2], loc[6]
        sec = meta.get(page, {}).get("L")
        if sec not in ("A", "B"):
            continue
        lines.append({"page": page, "num": num, "sec": sec, "text": text,
                      "start": "<%>" in text, "end": "<$>" in text})
    return lines


def words(text):
    text = re.sub(r"<!.*?>", "", text).replace("<%>", "").replace("<$>", "")
    text = re.sub(r"<->|<~>", ".", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"\{([^}]*)\}", r"\1", text)
    return [w for w in re.split(r"[.,\s]+", text) if w]


def readable(w):
    return bool(re.fullmatch(r"[a-z]+", w))


def glyphs(w):
    return GLYPH.findall(w)


def cls(w):
    g = glyphs(w)[0]
    g = {"cth": "t", "ckh": "k", "cph": "p", "cfh": "f"}.get(g, g)
    return g if g in ("y", "o", "d", "q", "s", "ch", "sh", "t", "k", "p", "f") else "x"


def paragraphs(lines):
    out, cur = [], []
    for ln in lines:
        if ln["start"] and cur:
            out.append(cur)
            cur = []
        cur.append(ln)
        if ln["end"]:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def gc_map(zl, it, gc):
    """Hard EM: most frequent EVA string (0 to 3 letters) for each v101 sign."""
    other = {(l["page"], l["num"]): words(l["text"]) for l in it}
    base = {(l["page"], l["num"]): words(l["text"]) for l in zl}
    pairs = []
    for l in gc:
        k = (l["page"], l["num"])
        g = words(l["text"])
        for src in (base, other):
            if k in src and len(src[k]) == len(g):
                pairs += [(a, b) for a, b in zip(g, src[k]) if readable(b)]
    pairs = Counter(pairs)
    prob = defaultdict(Counter)
    for (a, b), n in pairs.items():
        for i, ch in enumerate(a):
            pos = int(i * len(b) / len(a))
            for size in (1, 2):
                prob[ch][b[pos:pos + size]] += n
    for _ in range(6):
        logp = {c: {k: math.log(v / sum(t.values())) for k, v in t.items()} for c, t in prob.items()}
        new = defaultdict(Counter)
        for (a, b), n in pairs.items():
            best = {0: (0.0, ())}
            for ch in a:
                nxt = {}
                for j, (s, path) in best.items():
                    for size in range(4):
                        if j + size > len(b):
                            break
                        chunk = b[j:j + size]
                        v = s + logp[ch].get(chunk, -12.0)
                        if j + size not in nxt or v > nxt[j + size][0]:
                            nxt[j + size] = (v, path + (chunk,))
                best = nxt
            if len(b) in best:
                for ch, chunk in zip(a, best[len(b)][1]):
                    new[ch][chunk] += n
        prob = new
    return {c: t.most_common(1)[0][0] for c, t in prob.items()}


def gc_render(lines, table):
    def conv(w):
        return "".join(table.get(c, "?") for c in w) or "?"
    return [dict(l, text=("<%>" if l["start"] else "") + ".".join(conv(w) for w in words(l["text"]))
                 + ("<$>" if l["end"] else "")) for l in lines]


def binom_pmf(n, p):
    if p <= 0 or p >= 1:
        return [1.0 if k == round(n * p) else 0.0 for k in range(n + 1)]
    lg = math.lgamma
    return [math.exp(lg(n + 1) - lg(k + 1) - lg(n - k + 1) + k * math.log(p)
                     + (n - k) * math.log1p(-p)) for k in range(n + 1)]


def binom_draw(rng, n, p):
    return sum(rng.random() < p for _ in range(n))
