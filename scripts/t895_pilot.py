"""Neighbor feature likeness with frequency held. Pilot: the manuscript is only ever read through shuffled
draws and plants on shuffled copies. Bible stretches are controls and are scored in full."""
import html
import random
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

DL = Path("/Users/nathan/Source/voynich-log/dl")
TOK = re.compile(r"ch|sh|[^\W\d_]")
FILES = {"ZL": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}


def pages_of(path):
    """(language, lines) per folio page, P loci, readable words only, as T865 reads them."""
    lang, pages = {}, {}
    for raw in path.read_text(encoding="utf-8").split("\n"):
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if h:
            lang[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])).get("L")
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)(\w+)>\s*(.*)", raw)
        if not m or not m[4].startswith("P") or lang.get(m[1]) not in ("A", "B"):
            continue
        t = re.sub(r"<[-~]>", ".", m[5])
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        words = [x for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        if words:
            pages.setdefault(m[1], (lang[m[1]], []))[1].append(words)
    return [pages[p] for p in sorted(pages)]


def near(a, b):
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) <= 1
    if len(a) > len(b):
        a, b = b, a
    if len(b) - len(a) != 1:
        return False
    i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), len(a))
    return a[i:] == b[i + 1:]


class Cell:
    def __init__(self, pages, gallows):
        words, page, lang, pos, pairs = [], [], [], [], []
        for p, (lg, lines) in enumerate(pages):
            for line in lines:
                for j, w in enumerate(line):
                    if j:
                        pairs.append(len(words) - 1)
                    words.append(w)
                    page.append(p)
                    lang.append(lg)
                    pos.append(0 if j == 0 else 1 if j == len(line) - 1 else 2)
        self.n, self.a = len(words), np.array(pairs)
        count = Counter(zip(lang, words))
        band = [count[lg, w].bit_length() for lg, w in zip(lang, words)]
        keys = {}
        self.stratum = np.array([keys.setdefault(k, len(keys)) for k in zip(page, band, pos)])
        self.slots = np.argsort(self.stratum, kind="stable")
        self.members = [[] for _ in keys]
        for i, s in enumerate(self.stratum):
            self.members[s].append(i)
        types = {w: i for i, w in enumerate(sorted(set(words)))}
        toks = [tuple(TOK.findall(w)) for w in types]
        self.tid = np.array([types[w] for w in words])
        buckets = {}
        for i, t in enumerate(toks):
            for key in {t} | {t[:k] + t[k + 1:] for k in range(len(t))}:
                buckets.setdefault(key, []).append(i)
        T = len(toks)
        codes = {i * T + j for group in buckets.values() for i in group for j in group if near(toks[i], toks[j])}
        self.near, self.T = np.array(sorted(codes)), T
        ids = {}
        self.cat = {
            "first": np.array([ids.setdefault(t[0], len(ids)) for t in toks])[self.tid],
            "last": np.array([ids.setdefault(t[-1], len(ids)) for t in toks])[self.tid],
        }
        self.length = np.array([len(t) for t in toks], float)[self.tid]
        if gallows:
            bits = lambda w: (1 if "p" in w or "f" in w else 0) | (2 if "t" in w else 0) | (4 if "k" in w else 0)
            self.cat["gallows"] = np.array([bits(w) for w in types])[self.tid]
        self.binary = ("gallows",)
        self.features = ["length"] + list(self.cat)

    def draw(self, rng):
        """A token order that keeps every page, frequency band and line position in place."""
        out = np.empty(self.n, int)
        out[self.slots] = np.argsort(self.stratum + rng.random(self.n))
        return out

    def stats(self, order):
        x, y = order[self.a], order[self.a + 1]
        code = self.tid[x] * self.T + self.tid[y]
        at = np.minimum(np.searchsorted(self.near, code), len(self.near) - 1)
        keep = self.near[at] != code
        x, y = x[keep], y[keep]
        d = self.length - self.length.mean()
        out = [float((d[x] * d[y]).mean() / self.length.var())]
        for name, v in self.cat.items():
            hit = (v[x] & v[y]) > 0 if name in self.binary else v[x] == v[y]
            out.append(float(hit.mean()))
        return np.array(out)

    def null(self, rng, draws):
        got = np.array([self.stats(self.draw(rng)) for _ in range(draws)])
        return got, got.mean(0), got.std(0, ddof=1)

    def excess(self, value, mean):
        """Length: correlation above the null mean. Every other feature: share over null share, minus 1."""
        out = value / np.where(mean == 0, 1, mean) - 1
        out[..., 0] = value[..., 0] - mean[0]
        return out

    def plant(self, rng, name, q):
        order = self.draw(rng)
        r = random.Random(int(rng.integers(2**32)))
        v = self.length if name == "length" else self.cat[name]
        at = np.empty(self.n, int)
        at[order] = np.arange(self.n)
        for i in self.a:
            if r.random() >= q or (name in self.binary and not v[order[i]]):
                continue
            want = v[order[i]]
            slot = i + 1
            same = (lambda u: u & want) if name in self.binary else (lambda u: u == want)
            fits = [t for t in self.members[self.stratum[slot]] if same(v[t]) and at[t] > slot]
            if fits:
                t = r.choice(fits)
                other, held = at[t], order[slot]
                order[slot], order[other] = t, held
                at[t], at[held] = slot, other
        return order


def bible_pages(lang, size, start):
    raw = (DL / f"bible-corpus/bibles/{lang}.xml").read_text(encoding="utf-8")
    words, begins = [], []
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        v = re.findall(r"[^\W\d_]+", html.unescape(re.sub(r"<[^>]*>", " ", seg)).lower())
        words += v
        begins += [True] + [False] * (len(v) - 1) if v else []
    a = min(int(start * len(words)), max(0, len(words) - size))
    pages, line = [], []
    for i in range(a, min(a + size, len(words))):
        if (i - a) % 400 == 0:
            pages.append(("A", []))
            line = []
        if begins[i] or not pages[-1][1]:
            line = []
        if not line:
            pages[-1][1].append(line)
        line.append(words[i])
    return pages


def main():
    step = sys.argv[1]
    rng = np.random.default_rng(int(random.Random(f"pilot:{step}").getrandbits(32)))
    if step == "bible":
        rows = {}
        for lang in ("Latin", "German", "Italian", "French", "English", "Czech", "Hungarian", "Finnish", "Polish", "Spanish"):
            for start in (.05, .45, .85):
                c = Cell(bible_pages(lang, 23000, start), gallows=False)
                _, mean, sd = c.null(rng, 200)
                seen = c.excess(c.stats(np.arange(c.n)), mean)
                rows.setdefault(lang, []).append(seen)
            print(lang, " ".join(f"{n} {v:+.3f}" for n, v in zip(c.features, np.median(rows[lang], 0))), flush=True)
        every = np.array([r for v in rows.values() for r in v])
        for k, name in enumerate(c.features):
            print(f"ALL {name:7s} median {np.median(every[:, k]):+.3f} min {every[:, k].min():+.3f} max {every[:, k].max():+.3f}")
        return
    bars = {"length": .02, "first": .05, "last": .05, "gallows": .05}
    strengths = {"length": (.15, .20), "first": (.03,), "last": (.06,), "gallows": (.06, .09)}
    for reading, f in FILES.items():
        c = Cell(pages_of(DL / "ivtff" / f), gallows=True)
        got, mean, sd = c.null(rng, 4000)
        spread = np.where(np.arange(len(mean)) == 0, sd, sd / mean)
        nulls = c.excess(got, mean)
        cut = np.quantile(nulls, .999, axis=0)
        bar = np.array([bars[n] for n in c.features])
        print(reading, " ".join(f"{n} null {m:.4f} sd {v:.4f}" for n, m, v in zip(c.features, mean, spread)))
        fresh = np.array([c.excess(c.stats(c.draw(rng)), mean) for _ in range(200)])
        print("  shuffled: called", ((fresh >= bar) & (fresh > cut)).sum(0), "upper<bar", (fresh + 1.645 * spread < bar).sum(0),
              "of 200", flush=True)
        for name, qs in strengths.items():
            for q in qs:
                e = np.array([c.excess(c.stats(c.plant(rng, name, q)), mean) for _ in range(100)])
                called = ((e >= bar) & (e > cut)).sum(0)
                print(f"  plant {name:7s} q {q:.2f} median", " ".join(f"{v:+.3f}" for v in np.median(e, 0)), "called", called,
                      flush=True)


main()
