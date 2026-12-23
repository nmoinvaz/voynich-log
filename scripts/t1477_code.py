"""Recount under the reviewed code's conventions for unstated steps (results/t1477/unstated.csv),
with own random streams. Written after the blind pass was pushed.

Usage: t1477_code.py DL OUT.json
"""
import html, json, math, random, re, sys, unicodedata
from collections import Counter

DL, OUT = sys.argv[1], sys.argv[2]
REPS = 400
UNIT = re.compile("cth|ckh|cph|cfh|ch|sh|[a-z]")


def parse(path):
    lines, lang = [], {}
    for raw in open(path, encoding="utf-8"):
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            lang[head[1]] = head[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m or m[1] not in lang:
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
        first = "<%>" in text or m[3] == "@"
        text = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", text)).replace(",", ".")
        words = [w for w in text.split(".") if re.fullmatch("[a-z]+", w)]
        if words:
            lines.append((m[1], lang[m[1]], first, words))
    return lines


def units(lines):
    """(page, line-initial word, mid-line words) for non-first lines of 3+ words"""
    out = []
    for page, _, first, words in lines:
        if not first and len(words) >= 3:
            out.append((page, words[0], words[1:-1]))
    return out


def split(word, voynich):
    glyphs = UNIT.findall(word) if voynich else list(word)
    if len(glyphs) < 2:
        return None
    pre = "qo" if word.startswith("qo") else glyphs[0]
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
        self.rests = rests

    def score(self, target, label):
        rng = random.Random("1477|" + label)
        cands = [p for p, r in self.mid.items() if len(r) >= 250]
        if target not in cands or target == "qo":
            return None
        v = len(self.rests | {r for _, r in self.init[target]})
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
                den = math.log(size + 0.5 * v)
                scores[p] = sum(k * math.log(sub[r] + 0.5) for r, k in tally.items()) / total - den
            best = max(scores.values())
            wins[max(scores, key=scores.get)] += 1
            if target in scores and len(cands) > 1:
                gaps.append(scores[target] - max(s for p, s in scores.items() if p != target))
        gaps.sort()
        boot = random.Random("1477|q|" + label)
        lo, hi = [], []
        for _ in range(200):
            g = sorted(boot.choices(gaps, k=len(gaps)))
            lo.append(g[int(0.025 * len(g))])
            hi.append(g[int(0.975 * len(g)) - 1])
        mean = sum(gaps) / len(gaps)
        return {
            "words": len(self.init[target]),
            "identity_tokens": len(self.mid.get(target, [])),
            "size": size,
            "wins": {("identity" if p == target else p): w / REPS for p, w in sorted(wins.items())},
            "gap": mean,
            "lo": gaps[int(0.025 * len(gaps))],
            "hi": gaps[int(0.975 * len(gaps)) - 1],
            "gap_se": sd(gaps) / math.sqrt(len(gaps)),
            "lo_se": sd(lo),
            "hi_se": sd(hi),
        }


def sd(x):
    m = sum(x) / len(x)
    return math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1))


def bible(name):
    raw = open(f"{DL}/bible/{name}.xml", encoding="utf-8").read()
    letters = {"æ": "ae", "œ": "oe", "ð": "d", "þ": "th", "ł": "l", "ß": "ss", "ø": "o"}
    words = []
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        for w in re.findall(r"[^\W\d_]+", html.unescape(seg).lower()):
            t = "".join(c for c in unicodedata.normalize("NFD", w) if unicodedata.category(c) != "Mn")
            t = "".join(letters.get(c, c) for c in t.lower())
            t = "".join(c for c in t if c.isalpha()).replace("w", "uu").replace("j", "i").replace("k", "c")
            if t:
                words.append(t)
    return words


def pour(words, lines):
    it = iter(words)
    return [(page, lang, first, [next(it) for _ in ws]) for page, lang, first, ws in lines]


def plant(lines, src, dst, label):
    body = [ws for _, _, first, ws in lines if not first and len(ws) >= 3]
    ns = sum(ws[0][0] == src for ws in body)
    nt = sum(ws[0][0] == dst for ws in body)
    rate = min(1, 2 * nt / ns)
    rng = random.Random("1477|plant|" + label)
    out = []
    for page, lang, first, ws in lines:
        ws = list(ws)
        if not first and len(ws) >= 3 and ws[0][0] == src and len(ws[0]) >= 2 and rng.random() < rate:
            ws[0] = dst + ws[0][1:]
        out.append((page, lang, first, ws))
    return out, {"rate": rate, "src_words": ns, "dst_words": nt}


def main():
    res = {"controls": [], "voynich": []}
    lines = {k: parse(f"{DL}/ivtff/{f}-n.txt") for k, f in (("ZL", "ZL3b"), ("IT", "IT2a"))}
    for language, plants in (("Latin", (("d", "s", "T412a"), ("e", "m", "T412a2"))), ("German", (("d", "m", "both"),))):
        base = pour(bible(language), lines["ZL"])
        planted = {(src, dst, task): plant(base, src, dst, f"{language}{src}{dst}") for src, dst, task in plants}
        for layout in "AB":
            for (src, dst, task), (pl, info) in planted.items():
                r = Cells(units([l for l in pl if l[1] == layout]), False).score(dst, f"{language}{layout}|plant{src}{dst}")
                res["controls"].append(dict(text=f"{language} {layout}", target=dst, plant=src, task=task, **info, **r))
            c = Cells(units([l for l in base if l[1] == layout]), False)
            for t in sorted(c.init):
                if len(c.init[t]) >= 100 and t != "qo":
                    r = c.score(t, f"{language}{layout}|{t}")
                    if r:
                        res["controls"].append(dict(text=f"{language} {layout}", target=t, plant=None, task="both", **r))
    for tr in ("ZL", "IT"):
        for layout in "AB":
            c = Cells(units([l for l in lines[tr] if l[1] == layout]), True)
            for t in "ydst":
                r = c.score(t, f"{tr}{layout}|{t}") if t in c.init else None
                if r is None:
                    continue
                res["voynich"].append(dict(text=f"{tr} {layout}", target=t, **r))
    with open(OUT, "w") as f:
        json.dump(res, f, indent=1, sort_keys=True)
    for r in res["controls"] + res["voynich"]:
        top = sorted(r["wins"].items(), key=lambda kv: -kv[1])[:4]
        print(r["text"], r["target"], r.get("plant"), r["words"], round(r.get("rate", 0), 2),
              " ".join(f"{k} {v:.2f}" for k, v in top), f"gap {r['gap']:+.3f} ({r['lo']:+.3f} {r['hi']:+.3f})")


main()
