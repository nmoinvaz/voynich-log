#!/usr/bin/env python3
"""Recount of the T639 controls. See results/t1511/plan.md.

Usage: python3 -I -B t1511_recount.py IVTFF_DIR [--revert=STEP,...] [--seed=N]

Without options the reviewed code's conventions apply. --revert names steps to take back to the
reading used in the blind pass: words, starts, pages, packing, stream, null, or all.
"""
import math
import random
import re
import sys
from collections import Counter
from operator import itemgetter

DRAWS, TEXTS, ALPHA = 2000, 20, 0.01
ROLES = ("only", "first", "last", "second", "middle")


def load(path, revert=frozenset()):
    """Return {section: [paragraph]}; a paragraph is [(page, opening)]."""
    out, page, lang, para = {"A": [], "B": []}, None, None, []
    folio = r"f\w+" if "pages" in revert else r"f\d+[rv]\d?"

    def close():
        if para and lang in out:
            out[lang].append(list(para))
        para.clear()

    for raw in open(path, encoding="utf-8", errors="replace"):
        head = re.match(rf"<({folio})>\s+<!(.*)>", raw)
        if head:
            close()
            page = head.group(1)
            found = re.search(r"\$L=(\w)", head.group(2))
            lang = found.group(1) if found else None
            continue
        locus = re.match(rf"<({folio})\.\w+,([@+*=&~/!]?)P\w?>\s*(.*)", raw)
        if not locus:
            continue
        if locus.group(1) != page:
            continue
        text = locus.group(3).strip()
        if "starts" in revert and "<%>" in text:
            close()
        if "starts" in revert:
            start, end = "<%>" in text, "<$>" in text
        else:
            start, end = "<%>" in text or locus.group(2) == "@", False
        text = text.replace("<->", " ")
        text = re.sub(r"<[^>]*>", " " if "words" in revert else "", text)
        text = re.sub(r"@\d+;", "?", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"\{([^}]*)\}", r"\1", text)
        words = [w for w in re.split(r"[.,\s]+", text.strip()) if w]
        if "words" not in revert:
            words = [w for w in words if re.fullmatch(r"[a-z]+", w)]
        if words:
            if start:
                close()
            m = re.match(r"cth|ckh|cph|cfh|ch|sh|.", words[0])
            para.append((page, m.group(0)))
        if end:
            close()
    close()
    return out


def role(i, n):
    if n == 1:
        return "only"
    if i == 0:
        return "first"
    if i == n - 1:
        return "last"
    return "second" if i == 1 else "middle"


class Section:
    def __init__(self, paragraphs):
        self.lengths = [len(p) for p in paragraphs]
        self.text, self.pool, self.role, self.para = [], [], [], []
        for k, p in enumerate(paragraphs):
            for i, (page, opening) in enumerate(p):
                self.text.append(opening)
                self.role.append(role(i, len(p)))
                self.pool.append((page, self.role[-1]))
                self.para.append(k)
        n = self.n = len(self.text)
        self.pools = {}
        for i, key in enumerate(self.pool):
            self.pools.setdefault(key, []).append(i)
        self.adjacent = [(i, i + 1) for i in range(n - 1) if self.para[i] == self.para[i + 1]]
        long = [k for k, size in enumerate(self.lengths) if size >= 4]
        keep = set(long)
        lag = {d: [(i, i + d) for i in range(n - d)
                   if self.para[i] == self.para[i + d] and self.para[i] in keep]
               for d in (1, 2)}
        key = lambda pair: (self.role[pair[0]], self.role[pair[1]])
        counts = {d: Counter(map(key, lag[d])) for d in lag}
        self.shared = sorted(set(counts[1]) & set(counts[2]))
        self.weight = {d: {rp: min(counts[1][rp], counts[2][rp]) / counts[d][rp]
                           for rp in self.shared} for d in lag}
        self.lagpairs = {d: [(i, j, self.weight[d][key((i, j))]) for i, j in lag[d]
                             if key((i, j)) in self.weight[d]] for d in lag}

        # Padded layout: two blanks after each paragraph, so that no lag crosses one.
        self.layout, slot = [], 0
        for size in self.lengths:
            self.layout += list(range(slot, slot + size)) + [n, n]
            slot += size
        width = len(self.layout)
        bit = {}
        for position, line in enumerate(self.layout):
            if line < n:
                bit[line] = width - 1 - position
        self.masks = {d: [0] * len(self.shared) for d in (1, 2)}
        for d in (1, 2):
            for i, j, _ in self.lagpairs[d]:
                self.masks[d][self.shared.index(key((i, j)))] |= 1 << bit[i]

    def shuffle(self, rng):
        order = list(range(self.n))
        for members in self.pools.values():
            drawn = members[:]
            rng.shuffle(drawn)
            for a, b in zip(members, drawn):
                order[a] = b
        return order

    def getters(self, orders):
        return [itemgetter(*[order[i] if i < self.n else self.n for i in self.layout])
                for order in orders]

    def forward(self, text):
        return sum(text[i] == "q" and text[j] == "ch" for i, j in self.adjacent)

    def expectations(self, text):
        q, ch = Counter(), Counter()
        for i, o in enumerate(text):
            if o == "q":
                q[self.pool[i]] += 1
            elif o == "ch":
                ch[self.pool[i]] += 1

        def expect(i, j, top, bottom):
            a, b = self.pool[i], self.pool[j]
            size = len(self.pools[a])
            if a == b:
                return top[a] * bottom[b] / (size * (size - 1)) if size > 1 else 0.0
            return top[a] * bottom[b] / (size * len(self.pools[b]))

        return (math.fsum(expect(i, j, q, ch) for i, j in self.adjacent),
                math.fsum(expect(i, j, ch, q) for i, j in self.adjacent),
                math.fsum(w * expect(i, j, q, ch) for i, j, w in self.lagpairs[1]),
                math.fsum(w * expect(i, j, q, ch) for i, j, w in self.lagpairs[2]))

    def score(self, text, getters, source=None):
        """Return [(value, p)] for R1 and R2; (None, None) without expectation.

        The null permutes source, or the text itself when no source is given.
        """
        expected = self.expectations(text)
        def flags(line, glyph):
            return bytes([49 if o == glyph else 48 for o in line] + [48])
        identity = itemgetter(*self.layout)
        weights = [[self.weight[d][rp] for rp in self.shared] for d in (1, 2)]

        def counts(getter, q, ch):
            top = int(bytes(getter(q)), 2)
            low = int(bytes(getter(ch)), 2)
            fwd = (top & (low << 1)).bit_count()
            rev = (low & (top << 1)).bit_count()
            lagged = []
            for d, w in zip((1, 2), weights):
                both = top & (low << d)
                lagged.append(math.fsum(x * (both & m).bit_count()
                                        for x, m in zip(w, self.masks[d])))
            return (fwd, rev, *lagged)

        def contrast(a, ea, b, eb):
            if a and b:
                return math.log(a / ea) - math.log(b / eb)
            return math.inf if a else -math.inf if b else 0.0

        def values(c):
            return (contrast(c[0], expected[0], c[1], expected[1]),
                    contrast(c[2], expected[2], c[3], expected[3]))

        observed = values(counts(identity, flags(text, "q"), flags(text, "ch")))
        usable = (expected[0] > 0 and expected[1] > 0, expected[2] > 0 and expected[3] > 0)
        above = [0, 0]
        shuffled = text if source is None else source
        q, ch = flags(shuffled, "q"), flags(shuffled, "ch")
        for getter in getters:
            drawn = values(counts(getter, q, ch))
            for k in (0, 1):
                above[k] += drawn[k] >= observed[k] - 1e-12
        return [(observed[k], (1 + above[k]) / (len(getters) + 1)) if usable[k]
                else (None, None) for k in (0, 1)]

    def plant(self, text, target, rng):
        text = text[:]
        upper = {j: i for i, j in self.adjacent}
        while (now := self.forward(text)) != target:
            step = 1 if now < target else -1
            if step == 1:
                recipients = [j for j, i in upper.items() if text[i] == "q" and text[j] != "ch"]
            else:
                recipients = [j for j, i in upper.items() if text[i] == "q" and text[j] == "ch"]
            rng.shuffle(recipients)
            for j in recipients:
                donors = [d for d in self.pools[self.pool[j]] if (text[d] == "ch") == (step == 1)]
                rng.shuffle(donors)
                for d in donors:
                    text[j], text[d] = text[d], text[j]
                    if self.forward(text) == now + step:
                        break
                    text[j], text[d] = text[d], text[j]
                else:
                    continue
                break
            else:
                return None
        return text

    def cluster(self, text, target, rng, attempts=2000, revert=frozenset()):
        if "packing" in revert:
            return self.cluster_prefix(text, target, rng, attempts)
        marked = [o for o in text if o in ("q", "ch")]
        rest = [o for o in text if o not in ("q", "ch")]
        starts = [sum(self.lengths[:k]) for k in range(len(self.lengths))]
        parts = [list(range(a, a + size)) for a, size in zip(starts, self.lengths)]
        for _ in range(attempts):
            rng.shuffle(parts)
            rng.shuffle(marked)
            budget = int(rng.random() * len(marked))
            slots, unused = [], []
            for part in parts:
                if len(part) <= budget:
                    slots += part
                    budget -= len(part)
                else:
                    unused += part
            if not slots:
                continue
            others = rest + marked[len(slots):]
            rng.shuffle(others)
            made = [None] * self.n
            for s, o in zip(slots, marked):
                made[s] = o
            for s, o in zip(unused, others):
                made[s] = o
            if self.forward(made) == target:
                return made
        return None

    def cluster_prefix(self, text, target, rng, attempts):
        marked = [o for o in text if o in ("q", "ch")]
        rest = [o for o in text if o not in ("q", "ch")]
        starts = [sum(self.lengths[:k]) for k in range(len(self.lengths))]
        for _ in range(attempts):
            budget = round(rng.random() * len(marked))
            paragraphs = list(range(len(self.lengths)))
            rng.shuffle(paragraphs)
            slots = []
            for k in paragraphs:
                if len(slots) + self.lengths[k] > budget:
                    break
                slots += range(starts[k], starts[k] + self.lengths[k])
            pool = marked[:]
            rng.shuffle(pool)
            others = pool[len(slots):] + rest
            rng.shuffle(others)
            made = [None] * self.n
            for s, o in zip(slots, pool):
                made[s] = o
            fill = iter(others)
            made = [o if o is not None else next(fill) for o in made]
            if self.forward(made) == target:
                return made
        return None


def cell(section, revert=frozenset(), seed=639):
    rng = random.Random(seed)
    getters = section.getters([section.shuffle(rng) for _ in range(DRAWS)])
    expected = section.expectations(section.text)[0]
    target = round(2 * expected)
    tally = {kind: {"completed": 0, "R1": 0, "R2": 0, "both": 0} for kind in ("ordered", "cluster")}
    def shuffled():
        order = section.shuffle(rng)
        return [section.text[i] for i in order]

    def plant(base):
        return section.plant(base, target, rng)

    def cluster(base):
        return section.cluster(base, target, rng, revert=revert)

    def texts():
        if "stream" in revert:
            for _ in range(TEXTS):
                base = shuffled()
                yield "ordered", plant(base)
                yield "cluster", cluster(base)
        else:
            bases = [shuffled() for _ in range(TEXTS)]
            for kind, make in (("ordered", plant), ("cluster", cluster)):
                for base in bases:
                    yield kind, make(base)

    for kind, text in texts():
        if text is None:
            continue
        source = None
        if kind == "ordered":
            assert section.expectations(text) == section.expectations(section.text)
            if "null" not in revert:
                source = section.text
        assert section.forward(text) == getattr(section, "observed", target)
        assert Counter(text) == Counter(section.text)
        found = [value is not None and value > 0 and p < ALPHA
                 for value, p in section.score(text, getters, source)]
        t = tally[kind]
        t["completed"] += 1
        t["R1"] += found[0]
        t["R2"] += found[1]
        t["both"] += all(found)
    return expected, target, tally


def anchors(section):
    rows = []
    for top, bottom in (("q", "ch"),):
        observed = sum(section.text[i] == top and section.text[j] == bottom for i, j in section.adjacent)
        rows.append((observed, section.expectations(section.text)[0]))
    return rows[0]


def main(folder, revert, seed):
    print("reading section lines paragraphs observed expected target kind completed R1 R2 both")
    for reading in ("ZL3b", "IT2a"):
        data = load(f"{folder}/{reading}-n.txt", revert)
        for name in "AB":
            section = Section(data[name])
            observed = anchors(section)[0]
            expected, target, tally = cell(section, revert, seed)
            for kind, t in tally.items():
                print(reading, name, section.n, len(section.lengths), observed, f"{expected:.3f}", target,
                      kind, t["completed"], t["R1"], t["R2"], t["both"], flush=True)


if __name__ == "__main__":
    options = dict(a[2:].split("=", 1) for a in sys.argv[2:])
    steps = set(filter(None, options.get("revert", "").split(",")))
    if "all" in steps:
        steps = {"words", "starts", "pages", "packing", "stream", "null"}
    main(sys.argv[1], frozenset(steps), int(options.get("seed", 639)))
