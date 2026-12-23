#!/usr/bin/env python3
"""The recount under the reviewed code's conventions. Same arguments as t1264_recount.py, plus: OUTDIR unstated."""
import csv
import os
import random
import re
import sys
from collections import Counter
from operator import add, itemgetter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1264_recount as R  # noqa: E402

GLYPHS = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
ON = {"glyphs": True, "drop": True, "start": True, "places": True, "null": True}
BASE_EXACT = R.Cell.exact_expectation


def parse(reading):
    lang, hand, rows = {}, {}, []
    closed = True
    path = os.path.join(R.DATA, R.FILES[reading])
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
            if head:
                lang[head[1]] = head[2]
            meta = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
            if meta:
                hand[meta[1]] = dict(re.findall(r"\$(\w)=(\w+)", meta[2])).get("H")
            if head or meta:
                closed = True
                continue
            m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
            if not m:
                continue
            t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
            start = "<%>" in t or (m[3] == "@" if ON["start"] else closed)
            closed = "<$>" in t
            t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
            if ON["drop"]:
                words = [w for w in t.split(".") if re.fullmatch(r"[a-z]+", w)]
            else:
                t = re.sub(r"@\d+;", "?", t).replace("'", "")
                words = [w for w in re.split(r"\.", re.sub(r"\s", "", t).lower()) if w]
            if ON["glyphs"]:
                words = [tuple(GLYPHS.findall(w) if ON["drop"] else
                               re.findall(GLYPHS.pattern + "|.", w)) for w in words]
            else:
                words = [tuple(w) for w in words]
            if words:
                rows.append({"page": m[1], "hand": hand.get(m[1]), "lang": lang.get(m[1]),
                             "start": start, "words": words})
    lines, para, last_page = [], {}, {}
    count = 0
    for row in rows:
        g = row["lang"]
        fresh = row["start"] or g not in para or last_page[g] != row["page"]
        if fresh:
            count += 1
            para[g] = count
        last_page[g] = row["page"]
        lines.append(dict(row, para=para[g], first=fresh))
    size = Counter(ln["para"] for ln in lines)
    seen = Counter()
    for ln in lines:
        seen[ln["para"]] += 1
        ln["last"] = not ln["first"] and seen[ln["para"]] == size[ln["para"]]
    return lines


def place(k, n):
    if k == 0:
        return "first"
    if k == n - 1:
        return "last"
    if not ON["places"]:
        return "inner"
    return "second" if k == 1 else "mid"


class Cell(R.Cell):
    def __init__(self, lines):
        super().__init__(lines)
        self.groups, self.B, strata = {}, [], []
        for ln, (s, m) in zip(lines, self.spans):
            cls = "first" if ln["first"] else "last" if ln["last"] else "inner"
            for j in range(m):
                self.groups.setdefault((ln["para"], place(j, m), cls), []).append(s + j)
            by = {}
            for j in range(1, m):
                by.setdefault(place(j, m), []).append(len(self.B))
                self.B.append(s + j)
            strata.extend(by.values())
        self.strata = strata
        self.swap = [g for g in strata if len(g) > 1]

    def orders(self, rng, count):
        if not ON["null"]:
            yield from super().orders(rng, count)
            return
        A, B, rand = self.A, self.B, rng.random
        for _ in range(count):
            nb = B[:]
            for g in self.swap:
                v = [B[i] for i in g]
                for i in range(len(v) - 1, 0, -1):
                    j = int(rand() * (i + 1))
                    v[i], v[j] = v[j], v[i]
                for i, x in zip(g, v):
                    nb[i] = x
                for i in g:
                    if nb[i] == A[i]:
                        for _ in range(20):
                            j = g[int(rand() * len(g))]
                            if nb[j] != A[i] and nb[i] != A[j]:
                                nb[i], nb[j] = nb[j], nb[i]
                                break
            yield itemgetter(*nb)

    def stats(self, LK, F, pick):
        if not ON["null"]:
            return super().stats(LK, F, pick)
        return self.tally(Counter(map(add, self.getA(LK), pick(F))))

    def exact_expectation(self, F, L, spans=None):
        if not ON["null"]:
            return BASE_EXACT(self, F, L, spans)
        wanted = None if spans is None else {s for s, _ in spans}
        total = 0.0
        for s, m in self.spans:
            if wanted is not None and s not in wanted:
                continue
            by = {}
            for j in range(1, m):
                by.setdefault(place(j, m), []).append((s + j - 1, s + j))
            for g in by.values():
                if len(g) < 2:
                    total += sum(L[a] == F[b] != self.q for a, b in g)
                    continue
                cnt = Counter(F[b] for _, b in g)
                seconds = {b for _, b in g}
                for a, _ in g:
                    self_slot = a in seconds
                    total += (cnt[L[a]] - (self_slot and F[a] == L[a])) / (len(g) - self_slot)
        return total


def interval(v):
    """The reviewed bootstrap's order statistics."""
    v = sorted(v)
    return v[int(.025 * len(v))], v[int(.975 * len(v)) - 1]


def unstated(out):
    """Exact values with every convention on, then with one at a time put back to phase A's."""
    rows = []
    for off in [None, *ON]:
        for key in ON:
            ON[key] = key != off
        result = R.run_exact({r: parse(r) for r in R.FILES})
        for name, v in result.items():
            rows.append([off or "none", name, v["lines"], v["junctions"], v["O"],
                         f"{v['E']:.1f}", f"{v['OE']:.3f}"])
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "unstated_effects.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["put_back", "cell", "lines", "junctions", "O", "E", "OE"])
        w.writerows(rows)


R.parse = parse
R.interval = interval
R.Cell = Cell


if __name__ == "__main__":
    if sys.argv[2] == "unstated":
        unstated(sys.argv[1])
    else:
        R.main()
