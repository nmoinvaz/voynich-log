"""Recount of T412a and T412a2 from the reports and docstrings (see results/t1477/plan.md).

Usage: t1477_recount.py DL OUT.json [--drop-braces]
"""
import json, math, random, re, sys, unicodedata
from collections import Counter

DL, OUT = sys.argv[1], sys.argv[2]
DROP = "--drop-braces" in sys.argv
REPS = 400
UNIT = re.compile("cth|ckh|cph|cfh|ch|sh|[a-z]")


def parse(path):
    lines, lang = [], None
    for raw in open(path, encoding="utf-8", errors="replace"):
        head = re.match(r"<(f[^.>]+)>\s*(.*)", raw)
        if head:
            m = re.search(r"\$L=(\w)", head.group(2))
            lang = m.group(1) if m else None
            continue
        m = re.match(r"<(f[^.>]+)\.\d+[a-z]?,.(P\w*)[^>]*>\s*(.*)", raw)
        if not m:
            continue
        page, text = m.group(1), m.group(3).strip()
        first = "<%>" in text
        text = text.replace("<->", ".").replace("<~>", ".")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"\{[^}]*\}", "", text) if DROP else text.replace("{", "").replace("}", "")
        text = re.sub(r"@\d+;", "", text)
        words = [w for w in re.split(r"[.,\s]+", text) if w]
        lines.append((page, lang, first, words))
    return lines


def units(lines):
    """(page, line-initial word, mid-line words) for non-first lines of 3+ words"""
    out = []
    for page, _, first, words in lines:
        if not first and len(words) >= 3:
            out.append((page, words[0], words[1:-1]))
    return out


def split(word, voynich):
    if not re.fullmatch("[a-z]+", word):
        return None
    glyphs = UNIT.findall(word) if voynich else list(word)
    if len(glyphs) < 2:
        return None
    pre = "qo" if voynich and word.startswith("qo") else glyphs[0]
    return pre, word[len(pre):]


class Cells:
    def __init__(self, us, voynich):
        self.mid, self.init, rests = {}, {}, set()
        for page, first, mids in us:
            for w in mids:
                s = split(w, voynich)
                if s:
                    self.mid.setdefault(s[0], []).append(s[1])
                    rests.add(s[1])
            s = split(first, voynich)
            if s:
                self.init.setdefault(s[0], []).append((page, s[1]))
                rests.add(s[1])
        self.v = len(rests)

    def score(self, target, label):
        rng = random.Random("1477|" + label)
        cands = sorted(p for p, r in self.mid.items() if len(r) >= 250 or p == target)
        size = min(len(self.mid[p]) for p in cands)
        pages = {}
        for page, rest in self.init[target]:
            pages.setdefault(page, []).append(rest)
        names = sorted(pages)
        wins, gaps = Counter(), []
        for _ in range(REPS):
            tally = Counter()
            for page in rng.choices(names, k=len(names)):
                tally.update(pages[page])
            total = sum(tally.values())
            scores = {}
            for p in cands:
                sub = Counter(rng.sample(self.mid[p], size))
                den = math.log(size + 0.5 * self.v)
                scores[p] = sum(k * math.log(sub[r] + 0.5) for r, k in tally.items()) / total - den
            best = max(scores.values())
            top = [p for p in cands if scores[p] >= best - 1e-12]
            for p in top:
                wins[p] += 1 / len(top)
            if target in scores and len(cands) > 1:
                gaps.append(scores[target] - max(s for p, s in scores.items() if p != target))
        gaps.sort()
        boot = random.Random("1477|q|" + label)
        lo, hi = [], []
        for _ in range(200):
            g = sorted(boot.choices(gaps, k=len(gaps)))
            lo.append(quantile(g, 0.025))
            hi.append(quantile(g, 0.975))
        mean = sum(gaps) / len(gaps)
        return {
            "words": len(self.init[target]),
            "identity_tokens": len(self.mid.get(target, [])),
            "size": size,
            "wins": {("identity" if p == target else p): w / REPS for p, w in sorted(wins.items())},
            "gap": mean,
            "lo": quantile(gaps, 0.025),
            "hi": quantile(gaps, 0.975),
            "gap_se": sd(gaps) / math.sqrt(len(gaps)),
            "lo_se": sd(lo),
            "hi_se": sd(hi),
        }


def quantile(s, q):
    x = q * (len(s) - 1)
    i = int(x)
    return s[i] if i + 1 == len(s) else s[i] + (x - i) * (s[i + 1] - s[i])


def sd(x):
    m = sum(x) / len(x)
    return math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1))


def bible(name):
    import xml.etree.ElementTree as ET

    words = []
    for seg in ET.parse(f"{DL}/bible/{name}.xml").iter("seg"):
        t = unicodedata.normalize("NFD", (seg.text or "").lower())
        t = "".join(c for c in t if not unicodedata.combining(c)).replace("w", "uu")
        words += re.findall("[a-z]+", t)
    return words


def pour(words, lines, lang):
    out, i = [], 0
    for page, l, first, ws in lines:
        if l == lang:
            out.append((page, l, first, words[i : i + len(ws)]))
            i += len(ws)
    return out


def plant(us, src, dst, label):
    ns = sum(1 for _, w, _ in us if w[0] == src and len(w) > 1)
    nt = sum(1 for _, w, _ in us if w[0] == dst and len(w) > 1)
    rate = 2 * nt / ns
    rng = random.Random("1477|plant|" + label)
    out = [
        (p, dst + w[1:] if w[0] == src and len(w) > 1 and rng.random() < min(1, rate) else w, m)
        for p, w, m in us
    ]
    return out, {"rate": rate, "src_words": ns, "dst_words": nt}


def main():
    res = {"controls": [], "voynich": []}
    lines = {k: parse(f"{DL}/ivtff/{f}-n.txt") for k, f in (("ZL", "ZL3b"), ("IT", "IT2a"))}
    for language, plants in (("Latin", (("d", "s", "T412a"), ("e", "m", "T412a2"))), ("German", (("d", "m", "both"),))):
        words = bible(language)
        for layout in "AB":
            us = units(pour(words, lines["ZL"], layout))
            for src, dst, task in plants:
                planted, info = plant(us, src, dst, f"{language}{layout}{src}{dst}")
                r = Cells(planted, False).score(dst, f"{language}{layout}|plant{src}{dst}")
                res["controls"].append(dict(text=f"{language} {layout}", target=dst, plant=src, task=task, **info, **r))
            c = Cells(us, False)
            for t in sorted(c.init):
                if len(c.init[t]) >= 100:
                    r = c.score(t, f"{language}{layout}|{t}")
                    res["controls"].append(dict(text=f"{language} {layout}", target=t, plant=None, task="both", **r))
    for tr in ("ZL", "IT"):
        for layout in "AB":
            c = Cells(units([l for l in lines[tr] if l[1] == layout]), True)
            for t in "yd":
                r = c.score(t, f"{tr}{layout}|{t}")
                res["voynich"].append(dict(text=f"{tr} {layout}", target=t, **r))
    with open(OUT, "w") as f:
        json.dump(res, f, indent=1, sort_keys=True)
    for r in res["controls"] + res["voynich"]:
        top = sorted(r["wins"].items(), key=lambda kv: -kv[1])[:4]
        print(r["text"], r["target"], r.get("plant"), r["words"], round(r.get("rate", 0), 2),
              " ".join(f"{k} {v:.2f}" for k, v in top), f"gap {r['gap']:+.3f} ({r['lo']:+.3f} {r['hi']:+.3f})")


main()
