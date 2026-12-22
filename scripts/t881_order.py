"""T881. Do touching words have a preferred order once their edge glyphs are fixed?

Plan: results/t881/plan.md.
Usage: t881_order.py DL_DIR OUTDIR fixture|gate|score|after
"""
import collections
import copy
import functools
import hashlib
import html
import json
import math
import re
import sys
import unicodedata
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from random import Random

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t806_tie as t

SEED, DRAWS, ALPHA = 881, 999, .01
SHUFFLED, PLANTS, WORKERS = 40, 20, 3
SHARE, WEAKER = .5, .4  # plant weights 1 + share against 1 - share: 75/25 and 70/30
MAX_FOUND, MIN_FOUND = 2, 18
BAR_P, BAR_S, SKEW = .05, .04, 5
FREE = .5
NAMES = ("ZL", "IT")
NAIBBE = Path(__file__).resolve().parent.parent / "results/naibbe/sr_0.004.txt"
UNIT = re.compile(r"c[tkpf]h|ch|sh|.")


def check(ok, message):
    if not ok:
        sys.exit(f"check failed: {message}")


def generator(label):
    return np.random.default_rng(Random(f"{SEED}:{label}").getrandbits(64))


def layout(dl, name):
    """Currier A and B pages as (language, lines), each line a list of glyph-unit tuples."""
    pages, keep, language = {}, None, None
    for raw in (dl / "ivtff" / t.FILES[name]).read_text(encoding="utf-8").splitlines():
        if m := t.HEADER.match(raw):
            language = dict(re.findall(r"\$(\w)=(\w)", m[2])).get("L")
            keep = m[1] if language in ("A", "B") else None
        elif (m := t.LOCUS.match(raw)) and m[1] == keep:
            if words := t.parse(m[2]):
                pages.setdefault(keep, (language, []))[1].append([w for w, _ in words])
    return list(pages.values())


def bible(dl, language, need):
    raw = (dl / "bible" / f"{language}.xml").read_text(encoding="utf-8")
    words = []
    for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", raw, flags=re.S):
        text = unicodedata.normalize("NFC", html.unescape(seg).lower())
        words += "".join(c if unicodedata.category(c)[0] in "LM" else " " for c in text).split()
        if len(words) >= need:
            break
    return [tuple(w) for w in words]


def fill(pages, words):
    """The words poured into the page layout, stopping at the last page they fill."""
    out, used = [], 0
    for language, lines in pages:
        n = sum(map(len, lines))
        if used + n > len(words):
            break
        it = iter(words[used:used + n])
        out.append((language, [[next(it) for _ in line] for line in lines]))
        used += n
    return out


def one_edit(a, b):
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    a, b = sorted((a, b), key=len)
    i = next((i for i in range(len(a)) if a[i] != b[i]), len(a))
    return a[i:] == b[i + 1:]


class Corpus:
    """Interior words of every line, their exchange cells and the pairs read from them."""

    def __init__(self, pages, edge=1):
        ids, self.words, cells = {}, [], {}
        w, frame, page, language, line = [], [], [], [], []
        number = 0
        for p, (lang, lines) in enumerate(pages):
            for row in lines:
                for units in row[1:-1]:
                    if any("?" in u for u in units):
                        w.append(-1)
                        key = ("unreadable", len(w))
                    else:
                        if units not in ids:
                            ids[units] = len(self.words)
                            self.words.append(units)
                        w.append(ids[units])
                        key = (p, units[:edge], units[-edge:])
                    frame.append(cells.setdefault(key, len(cells)))
                    page.append(p)
                    language.append(0 if lang == "A" else 1)
                    line.append(number)
                number += 1
        self.w, self.frame, self.page, self.language, self.line = map(np.array, (w, frame, page, language, line))
        self.size = len(self.words)
        first, last = {}, {}
        self.head = np.array([first.setdefault(u[0], len(first)) for u in self.words])
        self.tail = np.array([last.setdefault(u[-1], len(last)) for u in self.words])
        self.heads, self.tails = len(first), len(last)
        self.base = np.argsort(self.frame, kind="stable")
        self.near = {}
        self.slots = self._slots()
        self.tables = {which: self._table(*self.slots[which]) for which in self.slots}

    def _slots(self):
        """adj: touching slots. cross: the same two columns, right word from half a page away."""
        rows = collections.defaultdict(list)
        for i, number in enumerate(self.line.tolist()):
            rows[number].append(i)
        by_page = collections.defaultdict(list)
        for number, slots in rows.items():
            by_page[int(self.page[slots[0]])].append(number)
        other = {}
        for numbers in by_page.values():
            half = len(numbers) // 2
            if half:
                for j, number in enumerate(numbers):
                    other[number] = rows[numbers[(j + half) % len(numbers)]]
        left = np.flatnonzero((self.line[:-1] == self.line[1:]) & (self.w[:-1] >= 0) & (self.w[1:] >= 0))
        cross = []
        for i in left.tolist():
            number = int(self.line[i])
            column = i + 1 - rows[number][0]
            far = other.get(number)
            if far is not None and column < len(far) and self.w[far[column]] >= 0:
                cross.append((i, far[column]))
        return {"adj": (left, left + 1), "cross": tuple(map(np.array, zip(*cross)))}

    def _table(self, left, right):
        """Observed over expected for each (last glyph, first glyph), per Currier language."""
        count = np.zeros((2, self.tails, self.heads))
        np.add.at(count, (self.language[left], self.tail[self.w[left]], self.head[self.w[right]]), 1)
        total = np.maximum(count.sum((1, 2), keepdims=True), 1)
        expected = count.sum(2, keepdims=True) * count.sum(1, keepdims=True) / total
        return (count + .5) / (expected + .5)

    def shuffle(self, rng, w=None):
        w = self.w if w is None else w
        order = np.argsort(self.frame + rng.random(len(w)) * .5)
        out = np.empty_like(w)
        out[self.base] = w[order]
        return out

    def terms(self, w, which):
        """Per pair of different words: language, both ids, times touching, times lower id first."""
        left, right = self.slots[which]
        a, b, lang = w[left], w[right], self.language[left]
        differ = a != b
        a, b, lang = a[differ], b[differ], lang[differ]
        lo, hi = np.minimum(a, b), np.maximum(a, b)
        keys, back = np.unique((lang * self.size + lo) * self.size + hi, return_inverse=True)
        n = np.bincount(back)
        k = np.bincount(back, weights=(a == lo))
        rest, hi = np.divmod(keys, self.size)
        lang, lo = np.divmod(rest, self.size)
        return lang, lo, hi, n, k

    def is_near(self, a, b):
        if (a, b) not in self.near:
            self.near[a, b] = one_edit(self.words[a], self.words[b])
        return self.near[a, b]

    def stats(self, w, which, parts):
        """T, S, pairs and adjacencies for each part, then the paper's skewed-pair count."""
        lang, lo, hi, n, k = self.terms(w, which)
        skewed = (int((np.abs(2 * k - n) > SKEW).sum()), len(n))
        repeat = n >= 2
        lang, lo, hi, n, k = lang[repeat], lo[repeat], hi[repeat], n[repeat], k[repeat]
        ratio = self.tables[which]
        forward = ratio[lang, self.tail[lo], self.head[hi]]
        backward = ratio[lang, self.tail[hi], self.head[lo]]
        p = forward / (forward + backward)
        over = (k - n * p) ** 2 - n * p * (1 - p)
        most = n * (n - 1) / 4
        near = None
        out = []
        for part in parts:
            if part == "all":
                keep = slice(None)
            elif part in ("A", "B"):
                keep = lang == (part == "B")
            elif part in ("free", "held"):
                keep = (self.free[lo] & self.free[hi]) == (part == "free")
            else:
                if near is None:
                    near = np.array([self.is_near(a, b) for a, b in zip(lo.tolist(), hi.tolist())], bool)
                keep = near if part == "one_edit" else ~near
            T, scale = over[keep].sum(), most[keep].sum()
            out.append((T, T / scale if scale else 0.0, len(n[keep]), int(n[keep].sum())))
        return out, skewed

    def test(self, rng, which="adj", w=None, parts=("all",), draws=DRAWS):
        """p = share of exchanged copies, plus one, whose T reaches the T of w."""
        w = self.w if w is None else w
        real, skewed = self.stats(w, which, parts)
        null = [self.stats(self.shuffle(rng, w), which, parts) for _ in range(draws)]
        result = {}
        for j, part in enumerate(parts):
            T, S, pairs, tokens = real[j]
            Ts = np.array([row[0][j][0] for row in null])
            result[part] = {
                "p": float((1 + (Ts >= T).sum()) / (draws + 1)), "T": float(T), "S": float(S),
                "S_null": float(np.mean([row[0][j][1] for row in null])),
                "z": float((T - Ts.mean()) / Ts.std()), "pairs": pairs, "adjacencies": tokens,
            }
        counts = np.array([row[1][0] for row in null])
        result["skewed"] = {
            "count": skewed[0], "pairs": skewed[1], "null_count": float(counts.mean()),
            "null_pairs": float(np.mean([row[1][1] for row in null])),
            "p": float((1 + (counts >= skewed[0]).sum()) / (draws + 1)),
        }
        return result


def planted(c, rng, share):
    """Draw each word from its cell. Every pair of words has its own order, favored by the weights."""
    base = c.shuffle(rng)
    pools = collections.defaultdict(list)
    for i, cell in enumerate(c.frame.tolist()):
        pools[cell].append(base[i])
    pools = {cell: np.array(v) for cell, v in pools.items()}
    salt = rng.integers(1, 2**31)
    out = base.copy()
    for i, cell in enumerate(c.frame.tolist()):
        pool = pools[cell]
        a = out[i - 1] if i and c.line[i] == c.line[i - 1] else -1
        if a < 0 or len(pool) == 1 or pool[0] < 0:
            out[i] = pool[rng.integers(len(pool))]
            continue
        lo, hi = np.minimum(pool, a), np.maximum(pool, a)
        bit = ((lo * 2654435761 + hi * 40503 + salt) >> 7) & 1
        weight = np.where(np.where(bit == 1, a == lo, a == hi), 1 + share, 1 - share)
        weight[pool == a] = 1
        out[i] = pool[rng.choice(len(pool), p=weight / weight.sum())]
    return out


@functools.cache
def manuscript(dl, name, edge=1):
    return Corpus(layout(dl, name), edge)


def gate_set(job):
    dl, name, arm, i = job
    c = manuscript(dl, name)
    label = f"gate:{name}:{arm}:{i}"
    if arm == "shuffled":
        w = c.shuffle(generator(label))
    else:
        w = planted(c, generator(label), SHARE if arm == "planted" else WEAKER)
    out = {}
    for which in ("adj", "cross"):
        r = c.test(generator(f"{label}:{which}"), which, w)["all"]
        out[which] = {key: r[key] for key in ("p", "S", "S_null", "z", "pairs", "adjacencies")}
    return out


def gate(dl):
    arms = {"shuffled": SHUFFLED, "planted": PLANTS, "planted_70_30": PLANTS}
    result = {}
    with ProcessPoolExecutor(WORKERS) as pool:
        for name in NAMES:
            result[name] = {}
            for arm, count in arms.items():
                sets = list(pool.map(gate_set, [(dl, name, arm, i) for i in range(count)]))
                summary = {"sets": count}
                for which in ("adj", "cross"):
                    rows = [s[which] for s in sets]
                    summary[which] = {
                        "found": sum(r["p"] <= ALPHA for r in rows),
                        "S_minus_null": float(np.mean([r["S"] - r["S_null"] for r in rows])),
                        "z_mean": float(np.mean([r["z"] for r in rows])),
                        "z_min": min(r["z"] for r in rows),
                        "p": [r["p"] for r in rows],
                    }
                result[name][arm] = summary
                print(name, arm, "found", summary["adj"]["found"], "of", count,
                      "S-null", round(summary["adj"]["S_minus_null"], 4),
                      "placebo found", summary["cross"]["found"], flush=True)
            result[name]["passed"] = (result[name]["shuffled"]["adj"]["found"] <= MAX_FOUND
                                      and result[name]["planted"]["adj"]["found"] >= MIN_FOUND)
    result["passed"] = all(result[name]["passed"] for name in NAMES)
    return result


def parts_checks(dl):
    words = t.parse("daiin<->chol.shey<~>qo?ey")
    check([("".join(w), g) for w, g in words] == [("daiin", 0), ("chol", 1), ("shey", 1), ("qo?ey", 2)], f"parse {words}")
    check(one_edit(tuple("abc"), tuple("abd")) and one_edit(tuple("abc"), tuple("ac"))
          and not one_edit(tuple("abc"), tuple("abc")) and not one_edit(tuple("abc"), tuple("cab")), "one_edit")
    for name in NAMES:
        c = manuscript(dl, name)
        w = c.shuffle(generator(f"fixture:{name}:slots"))
        real = c.w >= 0
        check(np.array_equal(w >= 0, real), f"{name} unreadable words moved")
        for key in (c.page, c.head, c.tail):
            a, b = (key[c.w[real]], key[w[real]]) if key is not c.page else (key[real], key[real])
            check(np.array_equal(a, b), f"{name} a slot changed its edge glyph")
        check(np.array_equal(np.sort(w), np.sort(c.w)), f"{name} words lost")
        check(all(np.allclose(c._table(*c.slots[which]), c.tables[which]) for which in c.slots), "table")


def fixture(dl):
    parts_checks(dl)
    naibbe = [tuple(UNIT.findall(w)) for w in NAIBBE.read_text(encoding="utf-8").split()]
    result = {"passed": True}
    for name in NAMES:
        pages = layout(dl, name)
        need = sum(len(line) for _, lines in pages for line in lines)
        texts = {"Latin": bible(dl, "Latin", need), "Naibbe": naibbe}
        result[name] = {}
        for text, words in texts.items():
            used = fill(pages, words)
            c = Corpus(used)
            row = {"pages": len(used), "layout_pages": len(pages)}
            for which in ("adj", "cross"):
                row[which] = c.test(generator(f"fixture:{name}:{text}:{which}"), which)["all"]
            row["passed"] = row["adj"]["p"] <= ALPHA and row["cross"]["p"] > ALPHA
            result["passed"] &= row["passed"]
            result[name][text] = row
            print(name, text, "adj p", row["adj"]["p"], "z", round(row["adj"]["z"], 1),
                  "placebo p", row["cross"]["p"], "passed", row["passed"], flush=True)
    return result


def verdict(rows):
    """rows: reading -> (adjacent p, placebo p, S minus its null mean)."""
    adj = [r[0] for r in rows]
    if all(p <= ALPHA for p in adj):
        return "supported" if all(r[1] > ALPHA for r in rows) else "explained-by-control"
    if all(r[0] > BAR_P and r[2] < BAR_S for r in rows):
        return "refuted"
    return "undecided"


def score(dl, out):
    for step in ("fixture", "gate"):
        path = out / f"{step}.json"
        check(path.exists(), f"{step}.json is missing")
        if not json.loads(path.read_text())["passed"]:
            return {"verdict": "control-failed", "failed": step}
    result = {"readings": {}}
    for name in NAMES:
        c = manuscript(dl, name)
        adj = c.test(generator(f"score:{name}:adj"), "adj", parts=("all", "A", "B", "one_edit", "rest"))
        cross = c.test(generator(f"score:{name}:cross"), "cross")
        strict = manuscript(dl, name, 2).test(generator(f"score:{name}:two_glyph"))["all"]
        result["readings"][name] = {"adjacent": adj, "placebo": cross, "two_glyph_frames": strict,
                                    "interior_words": int((c.w >= 0).sum()), "types": c.size}
        for label, r in (("adjacent", adj["all"]), ("placebo", cross["all"]), ("A", adj["A"]), ("B", adj["B"]),
                         ("one edit", adj["one_edit"]), ("rest", adj["rest"]), ("two-glyph", strict)):
            print(f"{name} {label:10s} p {r['p']:.3f} S {r['S']:+.4f} null {r['S_null']:+.4f} "
                  f"z {r['z']:6.2f} pairs {r['pairs']} adjacencies {r['adjacencies']}", flush=True)
        print(name, "skewed", adj["skewed"], flush=True)
    result["verdict"] = verdict([(r["adjacent"]["all"]["p"], r["placebo"]["all"]["p"],
                                  r["adjacent"]["all"]["S"] - r["adjacent"]["all"]["S_null"])
                                 for r in result["readings"].values()])
    print("verdict", result["verdict"])
    return result


def recell(c, w, edge):
    """c holding the words w, with exchange cells matched on that many glyphs at each end."""
    out, cells = copy.copy(c), {}
    keys = [("unreadable", i) if x < 0 else (p, c.words[x][:edge], c.words[x][-edge:])
            for i, (x, p) in enumerate(zip(w.tolist(), c.page.tolist()))]
    out.w, out.frame = w, np.array([cells.setdefault(key, len(cells)) for key in keys])
    out.base = np.argsort(out.frame, kind="stable")
    return out


def change(c):
    """Per word, the mean chance that an exchange puts another word in one of its slots."""
    slots = [(cell, x) for cell, x in zip(c.frame.tolist(), c.w.tolist()) if x >= 0]
    size = collections.Counter(cell for cell, _ in slots)
    same = collections.Counter(slots)
    chance = np.array([1 - same[cell, x] / size[cell] for cell, x in slots])
    words = np.array([x for _, x in slots])
    per_word = np.bincount(words, chance, c.size) / np.maximum(np.bincount(words, minlength=c.size), 1)
    return float(chance.mean()), per_word


def reach_set(job):
    dl, name, share, i = job
    c = manuscript(dl, name)
    label = f"reach:{name}:{share}:{i}"
    copy_ = recell(c, planted(c, generator(label), share), 2)
    r = copy_.test(generator(f"{label}:null"))["all"]
    return r["p"], r["S"] - r["S_null"]


def recount(dl, name):
    """T and S of the manuscript again, from the pages alone."""
    pairs = [(lang, a, b) for lang, lines in layout(dl, name) for row in lines
             for a, b in zip(row[1:-1], row[2:-1]) if not any("?" in u for u in a + b)]
    seen = collections.Counter((lang, a[-1], b[0]) for lang, a, b in pairs)
    lefts = collections.Counter((lang, a[-1]) for lang, a, _ in pairs)
    rights = collections.Counter((lang, b[0]) for lang, _, b in pairs)
    totals = collections.Counter(lang for lang, _, _ in pairs)
    order = collections.Counter((lang, a, b) for lang, a, b in pairs if a != b)

    def ratio(lang, a, b):
        expected = lefts[lang, a[-1]] * rights[lang, b[0]] / totals[lang]
        return (seen[lang, a[-1], b[0]] + .5) / (expected + .5)

    over, most = [], []
    for lang, a, b in sorted({(lang, *sorted((a, b))) for lang, a, b in order}):
        k = order[lang, a, b]
        n = k + order[lang, b, a]
        if n < 2:
            continue
        p = ratio(lang, a, b) / (ratio(lang, a, b) + ratio(lang, b, a))
        over.append((k - n * p) ** 2 - n * p * (1 - p))
        most.append(n * (n - 1) / 4)
    T = math.fsum(over)
    return T, T / math.fsum(most)


def after(dl, out):
    """Added after the score: a second count of T, and what the two-glyph exchange can find."""
    scored = json.loads((out / "score.json").read_text())["readings"]
    result = {}
    with ProcessPoolExecutor(WORKERS) as pool:
        for name in NAMES:
            T, S = recount(dl, name)
            real = scored[name]["adjacent"]["all"]
            check(abs(T - real["T"]) < 1e-6 and abs(S - real["S"]) < 1e-9, f"{name} recount {T} {S}")
            c, strict = manuscript(dl, name), manuscript(dl, name, 2)
            c, strict = manuscript(dl, name), manuscript(dl, name, 2)
            row = {"recount_T": T, "recount_S": S}
            row["changed_one_glyph"], _ = change(c)
            row["changed_two_glyphs"], per_word = change(strict)
            c.free = strict.free = per_word >= FREE
            for key, corpus, label in (("one_glyph", c, "adj"), ("two_glyphs", strict, "two_glyph")):
                r = corpus.test(generator(f"score:{name}:{label}"), parts=("free", "held"))
                row[f"split_{key}"] = {part: r[part] for part in ("free", "held")}
            for key, share in (("planted_75_25", SHARE), ("planted_70_30", WEAKER)):
                sets = list(pool.map(reach_set, [(dl, name, share, i) for i in range(PLANTS)]))
                row[key] = {"sets": PLANTS, "found": sum(p <= ALPHA for p, _ in sets),
                            "S_minus_null": float(np.mean([d for _, d in sets]))}
            result[name] = row
            print(name, json.dumps(row), flush=True)
    return result


def main():
    dl, out, step = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    out.mkdir(parents=True, exist_ok=True)
    if step in ("fixture", "gate"):
        result = {"fixture": fixture, "gate": gate}[step](dl)
    else:
        result = {"score": score, "after": after}[step](dl, out)
    inputs = [dl / "ivtff" / t.FILES[name] for name in NAMES] + [dl / "bible/Latin.xml", NAIBBE]
    result["sha256"] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
    (out / f"{step}.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
