"""Recount of T206: glyph pairs that separate paragraph first lines from later lines."""
import json
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

SEED = 1423
DRAWS = 1000
UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def paragraphs(path, braces):
    lang = None
    para = None
    out = []
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        if raw.startswith("#"):
            continue
        head = re.match(r"<(f\w+)>\s*(.*)", raw)
        if head:
            found = re.search(r"\$L=(\w)", head.group(2))
            lang = found.group(1) if found else None
            para = None
            continue
        locus = re.match(r"<f\w+\.\w+,[@+=*&~](\w)\w>\s*(.*)", raw)
        if not locus or locus.group(1) != "P":
            continue
        text = locus.group(2)
        if "<%>" in text:
            para = []
        if para is None:
            continue
        closes = "<$>" in text
        text = re.sub(r"<![^>]*>", "", text)
        text = text.replace("<->", ".").replace("<~>", ".").replace("<%>", "").replace("<$>", "")
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"\{([^}]*)\}", r"\1" if braces == "kept" else "", text)
        para.append([w for w in re.split(r"[.,]", text) if re.fullmatch(r"[a-z]+", w)])
        if closes:
            if lang in ("A", "B"):
                out.append((lang, para))
            para = None
    return out


def select(paras, lang):
    out = []
    for tag, para in paras:
        if tag != lang or len(para) < 3:
            continue
        lines = [[tuple(UNIT.findall(w)) for w in line if "p" not in w and "f" not in w]
                 for line in para]
        later = [line for line in lines[1:] if line]
        if lines[0] and later:
            out.append((lines[0], later))
    return out


def pairs(word):
    g = ("^",) + word + ("$",)
    return [(g[i], g[i + 1]) for i in range(len(g) - 1)]


def name(pair):
    return "".join(pair)


class Words:
    def __init__(self):
        self.cache = {}

    def __call__(self, word):
        got = self.cache.get(word)
        if got is None:
            got = self.cache[word] = pairs(word)
        return got


def divergence(first, later, get):
    lf = Counter(len(w) for w in first)
    ll = Counter(len(w) for w in later)
    nf, nl = len(first), len(later)
    weight = {n: (lf[n] / nf) / (ll[n] / nl) for n in ll}
    p = Counter()
    for w in first:
        for g in get(w):
            p[g] += 1
    q = Counter()
    for w, c in Counter(later).items():
        k = weight[len(w)] * c
        if k:
            for g in get(w):
                q[g] += k
    sp, sq = sum(p.values()), sum(q.values())
    terms, rates = {}, {}
    for g in sorted(set(p) | set(q)):
        a = p.get(g, 0) / sp
        b = q.get(g, 0) / sq
        m = (a + b) / 2
        t = 0.0
        if a:
            t += 0.5 * a * math.log2(a / m)
        if b:
            t += 0.5 * b * math.log2(b / m)
        terms[g] = t
        rates[g] = (a, b)
    return terms, rates


def summary(terms):
    js = math.fsum(terms.values())
    top = math.fsum(sorted(terms.values(), reverse=True)[:5]) / js
    edge = math.fsum(t for g, t in terms.items() if "^" in g or "$" in g) / js
    return js, top, edge


def quantiles(values):
    s = sorted(values)
    n = len(s)
    median = (s[(n - 1) // 2] + s[n // 2]) / 2
    return median, s[int(0.95 * n)]


def bootstrap_se(values, rounds=2000):
    rng = random.Random(SEED)
    meds, p95s = [], []
    for _ in range(rounds):
        m, h = quantiles(rng.choices(values, k=len(values)))
        meds.append(m)
        p95s.append(h)

    def sd(v):
        mean = math.fsum(v) / len(v)
        return math.sqrt(math.fsum((x - mean) ** 2 for x in v) / (len(v) - 1))

    return sd(meds), sd(p95s)


def analyze(paras, lang):
    chosen = select(paras, lang)
    get = Words()
    first = [w for f, _ in chosen for w in f]
    later = [w for _, ls in chosen for line in ls for w in line]
    terms, rates = divergence(first, later, get)
    js, top, edge = summary(terms)
    ranked = sorted(terms, key=lambda g: (-terms[g], name(g)))[:10]
    rng = random.Random(SEED)
    tops, edges, jss = [], [], []
    for _ in range(DRAWS):
        nf, nl = [], []
        for _, ls in chosen:
            i = rng.randrange(len(ls))
            for j, line in enumerate(ls):
                (nf if i == j else nl).extend(line)
        j_, t_, e_ = summary(divergence(nf, nl, get)[0])
        jss.append(j_)
        tops.append(t_)
        edges.append(e_)
    top_med, top_p95 = quantiles(tops)
    edge_med, edge_p95 = quantiles(edges)
    top_se = bootstrap_se(tops)
    edge_se = bootstrap_se(edges)
    if top >= 0.5 and top >= top_p95:
        verdict = "concentrated"
    elif top <= top_med:
        verdict = "spread"
    else:
        verdict = "undecided"
    return {
        "paragraphs": len(chosen),
        "first_words": len(first),
        "later_words": len(later),
        "js": js,
        "top5": top,
        "edge": edge,
        "verdict": verdict,
        "top10": [{"pair": name(g), "share": terms[g] / js, "first": rates[g][0],
                   "later": rates[g][1]} for g in ranked],
        "null_top5_median": top_med,
        "null_top5_p95": top_p95,
        "null_edge_median": edge_med,
        "null_edge_p95": edge_p95,
        "null_top5_se": top_se,
        "null_edge_se": edge_se,
        "null_js_mean": math.fsum(jss) / len(jss),
    }


def main():
    path, outdir = sys.argv[1], Path(sys.argv[2])
    outdir.mkdir(parents=True, exist_ok=True)
    for braces in ("deleted", "kept"):
        paras = paragraphs(path, braces)
        result = {lang: analyze(paras, lang) for lang in ("A", "B")}
        (outdir / f"recount_{braces}.json").write_text(json.dumps(result, indent=1) + "\n")
        for lang, r in result.items():
            print(braces, lang, {k: v for k, v in r.items() if k != "top10"})
            for row in r["top10"]:
                print("   ", row["pair"], f"{row['share']:.4f} {row['first']:.4f} {row['later']:.4f}")


if __name__ == "__main__":
    main()
