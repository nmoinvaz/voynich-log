"""Audit physical unit membership only. No study code is imported."""
import argparse
import csv
import hashlib
import io
import json
import re
from collections import Counter, defaultdict
from itertools import combinations, pairwise, permutations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/t1111/replay"
RESULTS = ROOT / "results"
OLD = "48fab421026b33ffe1cea647891b9c0b9e50ed7f"
ARC = Path.home() / "Source/voynich-research"
DL = Path.home() / "Source/voynich-log/dl"
HERB = "research/2026-12-14-manuscrits-apparentes/resultats-complets/recherche/locked.csv"
INK = "research/2026-12-15-au-bord-du-cahier/resultats/"
BATHS = "research/2026-12-15-les-deux-moities/resultats/"
MARKS = "research/2026-12-15-empreintes-en-miroir/resultats/retrieval.csv"
FIVE = tuple(range(75, 80))
READINGS = ("ZL3b", "IT2a", "GC2a")
FILES = {r: DL / f"ivtff/{r}-n.txt" for r in READINGS[:2]}
FILES["GC2a"] = DL / "ivtff_eva/GC-eva.txt"


def check(test, msg):
    if not test:
        raise ValueError(msg)


def read(path):
    with path.open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def csvtext(head, rows):
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(head.split())
    w.writerows(rows)
    return out.getvalue()


def seq(t):
    return " ".join(map(str, t))


def faces(leaves):
    return [f"f{i}{side}" for i in leaves for side in "rv"]


def assembly(perm, nested):
    mates = [159 - x for x in perm]
    return list(perm) + mates[::-1] if nested else [n for pair in zip(perm, mates) for n in pair]


def archive(mut):
    models, named, pairs, src = {}, {}, defaultdict(set), []
    for n, row in enumerate(read(ARC / HERB), 2):
        k, edge = row["order"], (row["r1"], row["r2"])
        pairs[k].add(edge)
        src.append(("S90", HERB, n, k, seq(edge), "local leaf pair"))
    a, b = pairs["sheet"], pairs["bound"]
    check((len(a), len(b), len(a & b), len(a | b)) == (26, 44, 6, 64), "herbal sets")
    photos = {r["crop"]: r["page"] for r in read(ARC / (INK+"sources.csv"))}
    for n, row in enumerate(read(ARC / (INK+"pairs.csv")), 2):
        if row["version"] == "Y":
            code = row["bottom"]
            # Bottom IDs refer to the reference mark series. Each has an exposed leaf below it.
            p = {"d03": "d02", "d08": "d07"}[code]
            src.append(("S149", INK+"pairs.csv", n, "proposed" if code == row["top"] else "comparison",
                        seq([photos[row["top"]], photos[p]]), "trace comparison only"))
        else:
            check(row["version"] == "D", "unknown trace comparison")
            bottom = {"f8v": "f7v", "f24v": "f23v"}[row["bottom"]]
            src.append(("S149", INK+"pairs.csv", n, "second view", seq([row["top"], bottom]),
                        "same material, secondary comparison"))
    for n, row in enumerate(read(ARC / MARKS), 2):
        src.append(("S151", MARKS, n, row["id"], seq([row["source"], row["target"]]), "transfer calibration"))
    edges = defaultdict(Counter)
    for n, r in enumerate(read(ARC / (BATHS+"orders.csv")), 2):
        order = tuple(map(int, r["order"].split()))
        for how in ("sequence", "nested"):
            nested = how == "nested"
            leaves = list(map(int, r[how].split()))
            if mut == "orientation" and n == 2:
                leaves.reverse()
            check(leaves == assembly(order, nested), "orientation or order")
            label = "current" if nested and leaves == list(range(75, 85)) else r["label"] if not nested else ""
            key = how[0].upper() + str(n).zfill(3)
            if label:
                named[label.lower()] = key
            openings = [f"{x}v-{y}r" for x, y in pairwise(leaves)]
            if nested:
                check(openings[4] == r["central"], "nested opening")
            else:
                check((seq(openings[::2]), seq(openings[1::2])) == (r["inside"], r["outside"]), "sequence")
            edges[how].update(openings)
            models[key] = (order, leaves, label, set(openings))
            src.append(("S150", BATHS+"orders.csv", n, key, seq(leaves), label or how))
    check(named == {"table14": "S062", "table15": "S036", "current": "N002"}, "named orders")
    for kind in "NS":
        check({o for k, (o, *_) in models.items() if k.startswith(kind)} == set(permutations(FIVE))
              and len(models) == 240, "permutation coverage")
    seen = set()
    for n, r in enumerate(read(ARC / (BATHS+"contacts.csv")), 2):
        edge = r["edge"]
        seen.add(edge)
        check(edge == r["verso"][1:]+"-"+r["recto"][1:], "edge label")
        flags = [int(edge in models[named[x]][3]) for x in ("current", "table14", "table15")]
        if mut == "contact" and n == 38:
            flags[0] ^= 1
        counts = [e[edge] for e in (edges["sequence"], edges["nested"])]
        check(flags + counts == [int(r[x]) for x in ("now", "table14", "table15", "n_sequence", "n_nested")],
              "opening flags")
        src.append(("S150", BATHS+"contacts.csv", n, r["relation"], edge, "contact only"))
    check(seen == {f"{x}v-{y}r" for x in range(75, 85) for y in range(75, 85)}, "contact grid")
    check([edges[k]["78v-81r"] for k in ("sequence", "nested")] == [120, 24], "pipe opening")
    return models, src


class Pages:
    """Keep only metadata, line lengths and locus eligibility."""
    def __init__(self, path):
        self.h, self.paras, self.p_lines = {}, defaultdict(list), Counter()
        self.heads, self.readable = Counter(), set()
        with path.open(encoding="utf8") as stream:
            for s in stream:
                h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", s)
                if h:
                    self.h[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2]))
                    continue
                m = re.match(r"<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)(\w+)>\s*(.*)", s)
                if not m:
                    continue
                p, sign, kind, text = m.groups()
                if sign in "@+*=&" and re.fullmatch(r"P\w", kind) and "<%>" in text:
                    self.heads[p] += 1
                t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
                clean = lambda x: re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", x)).replace(",", ".")
                if any(re.fullmatch("[a-z]+", w) for w in clean(t).split(".")):
                    self.readable.add(p)
                if not re.fullmatch(r"P\w?", kind):
                    continue
                if sign in "@+*=&":
                    self.p_lines[p] += 1
                length = sum(bool(re.fullmatch("[a-z]+", w)) for w in clean(t.replace("<->", ".")).split("."))
                if length:
                    if not self.paras[p] or sign == "@" or "<%>" in t:
                        self.paras[p].append([])
                    self.paras[p][-1].append(length)
        self.order = list(self.h)
        self.lengths = {p: sum(map(sum, lines)) for p, lines in self.paras.items()}
        m = [p for p in self.order if self.h[p].get("Q") == "M"]
        check(m == faces(range(75, 85)), "unexpected current quire M")
        for a in FIVE:
            check({self.h[p]["B"] for p in faces([a, 159-a])} == {str(a-74)}, "sheet identity")

    def arranged(self, leaves):
        pos = self.order.index("f75r")
        return self.order[:pos]+faces(leaves)+self.order[pos+20:]

    def sig(self, p):
        return tuple(self.h[p].get(k) for k in "IH")


def unit(it):
    return dict.fromkeys(it, 1)


def splits(frames, ids, name, labels, cells="AB"):
    frames[ids, name] = {k: v for k, (_, v) in labels.items()}
    for s in cells:
        frames[ids, name+" "+s] = {k: v for k, (label, v) in labels.items() if label == s}


def turns(f, books, leaves):
    for name, book in books.items():
        pages = book.arranged(leaves)
        turns = [(a, b) for a, b in pairwise(pages) if a in book.paras and b in book.paras
                 and a[-1] in "rv" and b[-1] in "rv"]
        facing = [(a, b) for a, b in turns if a[-1]+b[-1] == "vr" and a[:-1] != b[:-1]]
        f["743", name+" facing"] = unit(facing)
        f["743", name+" increasing"] = unit((a, b) for a, b in facing if int(b[1:-1]) > int(a[1:-1]))
        f["743", name+" turned"] = unit((a, b) for a, b in turns if a[-1] == "r" and b == a[:-1]+"v")
        if name != "GC2a":
            for lag in (1, 2):
                f["877", f"{name} same page lag {lag}"] = unit(
                    (p, i) for p in pages if book.h[p].get("H") in tuple("12345")
                    and book.h[p].get("L") in ("A", "B") and book.h[p].get("Q") != "T"
                    for i in range(book.heads[p]-lag))
    z = books["ZL3b"]
    pages = z.arranged(leaves)
    links = list(pairwise(p for p in pages if p in z.readable))
    f["296", "next readable"] = unit(links)
    f["296", "quire transition"] = unit((a, b) for a, b in links if z.h[a].get("Q") != z.h[b].get("Q"))
    pos = {p: i for i, p in enumerate(pages)}
    for L in "AB":
        good = {p for p in z.paras if z.h[p].get("L") == L and max(map(sum, z.paras[p])) >= 20}
        adj = [(p, q) for p, q in pairwise(pages) if p in good and q in good]
        f["198", "turn "+L] = unit(adj)
        f["199", "same leaf "+L] = unit((p, q) for p, q in adj if p.endswith("r") and q == p[:-1]+"v")
        f["199", "opening "+L] = unit((p, q) for p, q in adj if p.endswith("v") and q.endswith("r"))
        pools = Counter((z.sig(a), z.sig(b)) for a in good for b in good if abs(pos[b]-pos[a]) > 1)
        f["204 358", "matched "+L] = unit((p, q) for p, q in adj if pools[z.sig(p), z.sig(q)] >= 3)


def sheet_rows(book, leaves, nested):
    pages = book.arranged(leaves)
    depth = {x: i+1 for i, a in enumerate(leaves[:5]) for x in (a, 159-a)} if nested else {}
    rank = {p: i for i, p in enumerate(pages)}
    physical = defaultdict(dict)
    for p in pages:
        h = book.h[p]
        if h.get("Q") == "T" or h.get("H") not in tuple("12345") or h.get("L") not in ("A", "B"):
            continue
        if "B" in h and book.p_lines[p] and h.get("F", "?") in "abcdefuvwxyz":
            physical[h["Q"], h["B"]][h["F"] in "uvwxyz", p[-1]] = p
    eligible, positions = {}, {}
    for k, parts in physical.items():
        if not all(a in parts for a in product((False, True), "rv")):
            continue
        ps = [parts[a] for a in product((False, True), "rv")]
        if len({book.h[x]["L"] for x in ps}) != 1 or rank[ps[2]]-rank[ps[1]] == 1:
            continue
        lang = book.h[ps[0]]["L"]
        b = depth[int(ps[0][1:-1])] if k[0] == "M" else int(k[1])
        eligible[k] = (lang, 1)
        positions[k] = (lang, min(3, b))
    return eligible, positions


def layouts(f, book, leaves, nested):
    h, counts = {}, Counter()
    for p in book.order:
        face = re.match(r"f\d+[rv]", p)[0]
        h.setdefault(face, book.h[p])
        counts[face] += book.lengths.get(p, 0)
    m = faces(leaves)
    pos = {p: ord(v["P"]) for p, v in h.items() if counts[p]}
    pos.update(dict(zip(m, sorted(pos[p] for p in m))))
    ql, sheet, side, match = {}, {}, {}, {}
    groups, g291, halves = defaultdict(dict), defaultdict(list), defaultdict(list)
    for p, v in h.items():
        if counts[p] < 30 or v.get("L") not in ("A", "B"):
            continue
        q, lang = ql[p] = v["Q"], v["L"]
        g291[q, lang].append(p)
        match[p] = v.get("H"), v.get("I")
        if "B" not in v or v.get("F", "?") not in "abcdefuvwxyz":
            continue
        sheet[p] = q, v["B"]
        side[p] = int(v["F"] in "uvwxyz")
        groups[sheet[p]][side[p], p[-1]] = p
        if q != "M" or nested:
            b = leaves.index(int(p[1:-1])) if q == "M" else int(v["B"])-1
            halves[q, lang, 1+(min(b, 9-b) if q == "M" else b), side[p]].append(p)
    reset, ranks = {}, {}
    for (q, lang), cells in g291.items():
        if len(cells) >= 4:
            for i, p in enumerate(sorted(cells, key=pos.get)):
                reset[p] = lang, i < 2
                ranks[p] = lang, i
    splits(f, "292", "first two", reset)
    splits(f, "292", "rank", ranks)
    use = {}
    for k, d in groups.items():
        if all(a in d for a in product((0, 1), "rv")):
            ps = [d[a] for a in product((0, 1), "rv")]
            if len({ql[p] for p in ps}) == 1 and pos[ps[2]]-pos[ps[1]] != 1:
                use[k] = ps
    distances = {}
    for k, ps in use.items():
        dd = tuple(abs(pos[a]-pos[b]) for a, b in product(ps[:2], ps[2:]))
        distances[k] = ql[ps[0]][1], dd
    splits(f, "284", "binding", distances)
    for matched, ids in [(False, "294 303 305 706"), (True, "295")]:
        curves, available = {}, set()
        def strata(p):
            return ql[p], match[p] if matched else ()
        for a, b in combinations(sorted(ql), 2):
            if strata(a) != strata(b) or sheet.get(a) in use and sheet.get(a) == sheet.get(b):
                continue
            curves[a, b] = ql[a][1], abs(pos[a]-pos[b])
            available.add(strata(a))
        eligible = {k: distances[k] for k, ps in use.items()
                    if len({strata(p) for p in ps}) == 1 and strata(ps[0]) in available}
        splits(f, ids, "partner" if not matched else "matched partner", eligible)
        splits(f, ids if matched else ids+" 284", "matched reference" if matched else "reference", curves)
        if not matched:
            f["706", "partner hand groups"] = {k: (tuple(sorted({match[p][0] or "?" for p in use[k]})), d)
                                                for k, (_, d) in eligible.items()}
    buckets = defaultdict(list)
    for (q, l, s, i), left in halves.items():
        if i:
            continue
        for (q2, l2, t, j), right in halves.items():
            if (q2, l2, j) == (q, l, 1) and s != t:
                buckets[q, l, s+t].append((tuple(left), tuple(right), abs(s-t)))
    couples, pairs = {}, {}
    for (q, l, total), group in buckets.items():
        if len({n for _, _, n in group}) > 1:
            for a, b, delta in group:
                key = q, l, a[0][:-1], b[0][:-1]
                couples[key] = l, (total, delta)
                for x, y in product(a, b):
                    pairs[q, x, y] = l, (total, delta)
    for tag, data in [("nest leaves", couples), ("nest faces", pairs)]:
        ids = "301 302 305"
        splits(f, ids, tag, data)
        for q in "ABCMT":
            f[ids, tag+" quire "+q] = {k: v for k, (_, v) in data.items() if k[0] == q}
    eligible, positions = sheet_rows(book, leaves, nested)
    splits(f, "879", "eligible sheets", eligible)
    splits(f, "879", "eligible and bin", positions)
    # Hold current eligibility fixed for a separate depth-only coverage check.
    original, _ = sheet_rows(book, list(range(75, 85)), True)
    f["879", "bin only"] = {k: min(3, leaves.index(74+int(k[1]))+1 if k[0] == "M" else int(k[1]))
                           for k in original if nested or k[0] != "M"}


def lags(f, z, leaves):
    order = z.arranged(leaves)
    for L in "AB":
        pages = [p for p in order if p in z.paras and z.h[p].get("L") == L]
        bl = {p: sum(sum(para[1:]) for para in z.paras[p])//24 for p in pages}
        active = [p for p in pages if bl[p]]
        for k in (1, 2, 4, 8, 16, 32):
            units = {(a, b): (z.h[a].get("Q") == z.h[b].get("Q"))
                     for a, b in zip(active, active[k:])}
            f["270", f"{L} lag {k}"] = unit(units)
            if k <= 8:
                for same in (True, False):
                    pairs = {(a, b): bl[a]*bl[b] for (a, b), q in units.items() if q == same}
                    label = "same" if same else "cross"
                    f["271", f"{L} {label} lag {k}"] = unit(pairs)
                    f["271", f"{L} {label} blocks {k}"] = {(a, b, i): 1 for (a, b), n in pairs.items()
                                                            for i in range(n)}
            f["270", f"{L} blocks {k}"] = {(a, b, i): 1 for a, b in units for i in range(bl[a]*bl[b])}
        if L == "B":
            large = [p for p in pages if z.lengths[p] >= 30]
            f["276", "B page groups of four"] = {p: i//4 for i, p in enumerate(large)}


def membership(f, books, leaves):
    for name in READINGS[:2]:
        book = books[name]
        for L in "AB":
            pages = [p for p in book.arranged(leaves) if book.h[p].get("L") == L
                     and book.h[p].get("Q") != "T" and book.lengths.get(p, 0) >= 40]
            tags = {p: tuple(book.h[p].get(k) for k in "QBIH") for p in pages}
            n = sum(max(0, length-2) for p in pages for para in book.paras[p] for length in para)
            f["884 893" if L == "B" else "884", f"{name} {L} pages"] = tags
            if L == "B":
                check((len(pages), n) == (59, 9425 if name == "ZL3b" else 9373), "slot inventory")
                # The full classification is a function of the tags of the same fixed pages.
                f["893", f"{name} B slots"] = {(p, j): tags[p] for p in pages for j in range(
                    sum(max(0, x-2) for para in book.paras[p] for x in para))}
    for r in read799():
        f["893", r[0]+" "+r[1]] = unit(range(int(r[2])))


def read799():
    lines = (RESULTS/"t799/REPORT.md").read_text().split("## Observed classes")[1].splitlines()
    return [tuple(c.strip() for c in l.split("|")[1:4]) for l in lines
            if l.startswith(("| ZL3b |", "| IT2a |")) and l.rstrip().endswith(("main |", "beside |"))]



def other_frames(f, books, leaves, nested):
    """Page cuts from the archived eligibility rules, without the statistics."""
    z = books["ZL3b"]
    a = z.arranged(leaves)
    for L in "AB":
        f["191", "within-page "+L] = unit((p, i) for p in a if z.h[p].get("L") == L
            for i in range(sum(sum(x) >= 20 for x in z.paras.get(p, []))-1))
    for name in READINGS[:2]:
        book = books[name]
        order = book.arranged(leaves)
        h = book.h
        key = lambda p: (int(re.match(r"f(\d+)", p)[1]), p[len(re.match(r"f\d+", p)[0]):])
        rank = dict(zip(faces(leaves), range(20)))
        def folio(p):
            return (75, rank[p]) if p in rank else (key(p)[0], key(p)[1])
        hand = sorted((p for p in order if p in book.paras and h[p].get("H") == "2"
                       and h[p].get("L") == "B"), key=folio)
        check(len(hand) == 46, "T620 page set")
        f["400", name+" hand 2 halves"] = {p: i < len(hand)//2 for i, p in enumerate(hand)}
        folios = list(dict.fromkeys(key(p)[0] for p in hand))
        check(len(folios) == 22, "T620 leaf set")
        f["690", name+" eligible gaps"] = unit((folios[j-1], folios[j]) for j in range(4, len(folios)-3))
        f["690", name+" split membership"] = {j: frozenset(folios[:j]) for j in range(4, len(folios)-3)}
        herbal = [p for p in order if h[p].get("I") == "H" and h[p].get("L") in ("A", "B")
                  and book.lengths.get(p, 0) >= 40]
        check(herbal == [p for p in book.order if p in set(herbal)], "herbal order")
        groups = re.findall(r"^\| [^|]+ \| (f\d+[rv](?: f\d+[rv])+?) \| \d", (RESULTS/"t782/plan.md").read_text(), re.M)
        f["874", name+" herbal pairs"] = unit((x, y) for g in groups for x, y in combinations(g.split(), 2)
                                    if abs(herbal.index(x)-herbal.index(y)) >= 4)
        for n in "123":
            order_h = sorted((p for p in order if h[p].get("H") == n and p in book.paras
                              and (n != "1" or z.h[p].get("I") == "H")), key=folio)
            f["800", name+" H"+n+" quire"] = {p: z.h[p]["Q"] for p in order_h}
            if name == "ZL3b":
                pages = sorted((p for p in order if h[p].get("H") == n and p in book.paras),
                               key=lambda p: (h[p]["Q"], folio(p)))
                # The positions in a block are identified by page and local index.
                for size, ids in ((1000, "683"), (500, "712")):
                    stream = [(p, i) for p in pages for i in range(z.lengths[p])]
                    f[ids, f"H{n} planned blocks"] = {i: tuple(stream[i*size:(i+1)*size])
                                                       for i in range(len(stream)//size)}
    ordering = list(leaves[:5] if nested else leaves[::2])
    f["301 302 307", "M reference path"] = unit(tuple(sorted(pair)) for pair in pairwise(ordering))
    # The alternative is a change inside M. These published units are outside M
    # or depend on invariant physical sets. Load only inventory counts.
    check([p for p in z.order if z.h[p].get("Q") != "M"] == [p for p in a if z.h[p].get("Q") != "M"],
          "outside M")
    for ids, name, count in [
            ("185 187", "herbal A pages", 51), ("307 308", "herbal A sheets", 23),
            ("306", "same-sheet A", 28), ("306", "same-sheet B", 20),
            ("562", "mixed-quire bifolia", 20), ("881", "alternate quire types", 117),
            ("745 761", "cross-quire S", 3839), ("745 761", "cross-quire H", 2611),
            ("745 761", "cross-quire X", 2936), ("745 761", "cross-quire U", 12807)]:
        f[ids, name] = unit(range(count))
    # Project the published common partner reference onto its own identities.
    for (ids, label), rows in list(f.items()):
        if ids == "743" and not label.endswith("increasing"):
            f["847 876" if label.startswith("ZL3b") else "847", label+" reference only"] = rows
        if ids == "296":
            f["876 882", label+" reference only"] = rows
        if ids == "874":
            f["878 880", label+" reference only"] = rows
            f["880", label+" literal"] = {p:1 for p in rows if p != ("f27r", "f42r")}
            f["880", label+" no arum"] = {p:1 for p in rows if p not in
                                         {("f27r", "f42r"), ("f28r", "f42r")}}
        if ids == "294 303 305 706" and label in ("partner", "partner B"):
            f["636 646 659 671 677 686 702 791", label+" reference only"] = rows
        if ids == "301 302 305" and label == "nest leaves":
            f["636 646 659 671 677 686", "nest leaves reference only"] = rows


def extra_checks(f):
    expected = {"within-page A": 119, "within-page B": 350, "H1 planned blocks": 20,
                "H2 planned blocks": 21, "H3 planned blocks": 23}
    for key, values in f.items():
        labels, frame = key
        if labels in ("712", "191"):
            check(len(values) == expected[frame], f"{key} {len(values)}")
        if labels == "874":
            check(len(values) == 14, "herbal pairs")
        if labels == "880":
            check(len(values) == (13 if frame.endswith("literal") else 12), "herbal sensitivity")
        if labels == "690" and frame.endswith("gaps"):
            gaps = [(int(a), int(b)) for a, b in re.findall(
                r"^\| \d+ \| f(\d+)[rv]\d? / f(\d+)[rv]", (RESULTS/"t620/t620.md").read_text(), re.M)]
            check(gaps == list(values)*2, "hand 2 gaps")
    return csvtext("findings frame units", ((ids, name, len(v)) for (ids, name), v in sorted(f.items())))


def frames(books, leaves, nested):
    f = {}
    turns(f, books, leaves)
    layouts(f, books["ZL3b"], leaves, nested)
    lags(f, books["ZL3b"], leaves)
    membership(f, books, leaves)
    other_frames(f, books, leaves, nested)
    return f


def delta(old, new, missing=()):
    missed = set(missing)
    lost = old.keys()-new.keys()-missed
    moved = {k for k in old.keys() & new.keys() if old[k] != new[k]}-missed
    changed = len(lost)+len(moved)
    n = len(old)
    return (n, len(lost), len(moved), len(new.keys()-old.keys()), len(missed), changed,
            f"{100*changed/n:.3f}" if n else "", int(20*changed > n) if n and len(missed) < n else "")


def tests(mut):
    toy = delta(unit(pairwise("abcd")), unit(pairwise("acbd")))
    check(toy[1:4] == (3, 0, 3), "directed edges")
    old, new = unit(range(20)), unit(range(19))
    check(delta(old, new)[-1] == (1 if mut == "threshold" else 0), "strict cutoff")
    new[2] = 2
    check(delta(old, new)[1:6] == (1, 1, 0, 0, 2) and delta(old, new)[-1], "moving member")
    check(delta(old, new, () if mut == "coverage" else [19])[4:6] == (1, 1), "unknown rank")


def baseline(f, mut):
    checks = []
    def require(name, obs, target):
        checks.append((name, obs, target))
        check(obs == target, f"{name} found {obs}, expected {target}")
    def sizes(labels, names, counts):
        for name, value in zip(names, counts, strict=True):
            require(name, len(f[labels, name]), value)
    sizes("198", ["turn A", "turn B"], [101, 68])
    sizes("199", ["same leaf A", "same leaf B", "opening A", "opening B"], [51, 35, 37, 23])
    sizes("204 358", ["matched A", "matched B"], [100, 68])
    sizes("296", ["next readable", "quire transition"], [224 if mut == "baseline" else 225, 17])
    for name in READINGS:
        sizes("743", [name+" "+x for x in ("facing", "increasing", "turned")], [81, 81, 86])
    for name in READINGS[:2]:
        data = json.loads((RESULTS/f"t784/counts_{name}.json").read_text())["pooled"]
        sizes("877", [name+" same page lag "+k for k in "12"], [data["pairs"], data["pairs_two_apart"]])
    for ids, suffix, counts in [
        ("284", "binding", [34, 19, 15]), ("294 303 305 706", "partner", [30, 18, 12]),
        ("295", "matched partner", [23, 15, 8]), ("879", "eligible sheets", [26, 16, 10])
    ]:
        sizes(ids, [suffix+x for x in ("", " A", " B")], counts)
    sizes("301 302 305", ["nest leaves", "nest faces"], [45, 174])
    for lang, target in [("A", 10), ("B", 7)]:
        require("quire groups "+lang, sum(i == 0 for i in f["292", "rank "+lang].values()), target)
    for lang, targets in [("A", [148, 293, 442, 679]), ("B", [258, 546, 1122, 1813])]:
        sizes("271", [f"{lang} cross blocks {k}" for k in (1, 2, 4, 8)], targets)
    require("archived recurrence classes", len(read799()), 10)
    return checks



def inventory(initial):
    # The earlier index omitted several producers. The finding text and its result take priority.
    old = {r["id"]: r for r in read(RESULTS/"t763/finding_audit.csv")}
    producers = {r["script"].removesuffix(".py") for r in read(RESULTS/"t763/scripts.csv")}
    active = defaultdict(list)
    for ids, name in initial:
        for x in ids.split():
            active[f"F{x}"].append(name)
    by_task = {r["id"]:r for r in read(ROOT/"tasks.csv")}
    rows = []
    for r in read(ROOT/"findings.csv"):
        number = r["id"]
        if int(number[1:]) > 894:
            continue
        task = r["task_id"]
        source = old.get(number, {}).get("script_candidates", "")
        matching = [s for s in source.split() if s in producers]
        why = "outside layout audit"
        if number in active:
            why = "audited"
        elif number in {"F277", "F282", "F285", "F286", "F287", "F288"}:
            why = "running word distances or synthetic previous-page inputs"
        elif number in {"F463", "F464", "F465", "F466", "F632", "F660", "F662", "F873"}:
            why = "whole quire omission or held-out group only"
        elif number in {"F883"}:
            why = "audit of other inputs"
        elif number == "F200":
            why = "labels per result file"
        if active.get(number) or why != "outside layout audit":
            rows.append((number, task, r["verdict"], r["result_file"].strip(), seq(matching),
                         by_task.get(task, {}).get("script", ""), why, len(active.get(number, []))))
    check(set(active) <= {r[0] for r in rows}, "unlinked finding")
    return csvtext("finding task outcome result_file T763_candidates task_script scope frames", rows)


def sweep(models, books, initial):
    cases = []
    examples = []
    union = defaultdict(lambda: defaultdict(set))
    ranges = defaultdict(list)
    orders = []
    for key, (_, leaves, label, openings) in sorted(models.items()):
        nested = key[0] == "N"
        changed = frames(books, leaves, nested)
        check(initial.keys() == changed.keys(), "frame inventory")
        if label == "current":
            check(initial == changed, "identity")
        active = defaultdict(set)
        for ids, title in sorted(initial):
            ref = initial[ids, title]
            alt = changed[ids, title]
            unavailable = set()
            if (title.startswith("nest ") or title == "bin only") and not nested:
                unavailable = {u for u in ref if u[0] == "M"}
            out = delta(ref, alt, unavailable)
            n, lost, moved, added, missing, hit, pct, flag = out
            if ids in {"877", "893", "884", "884 893", "800", "191"} or title.endswith("turned"):
                check(not (hit or added or missing), f"broken invariant {title}")
            if label in ("Table14", "Table15") and title in ("next readable", "ZL3b facing", "quire transition",
                                                              "partner", "eligible sheets", "ZL3b eligible gaps"):
                for kind, keys in [("lost", ref.keys()-alt.keys()), ("new", alt.keys()-ref.keys()),
                                   ("reclassified", [x for x in ref.keys() & alt.keys() if ref[x] != alt[x]])]:
                    examples.extend((key, title, kind, seq(u)) for u in sorted(keys))
            ranges[ids, title, key[0]].append((key, *out))
            scope = ("reference" if title.endswith("reference only") else
                     "unscored" if "planned blocks" in title else
                     "diagnostic" if title.endswith("increasing") or title == "M reference path" else "physical")
            cases.append((key, ids, title, scope, *out))
            if flag == 1:
                for i in ids.split():
                    active[scope].add("F"+i)
                    union["F"+i, scope][key[0]].add(key)
        orders.append((key, label, seq(leaves), int("78v-81r" in openings),
                       *(seq(sorted(active[k])) for k in ("physical", "diagnostic", "reference", "unscored"))))
    bounds = []
    for (ids, title, model), rows in sorted(ranges.items()):
        nums = [r[6] for r in rows]
        by_name = {r[0]: r[6] for r in rows}
        bounds.append((ids, title, model, rows[0][1], min(nums), max(nums), max(r[5] for r in rows),
                       sum(r[-1] == 1 for r in rows), by_name.get("S062", ""), by_name.get("S036", "")))
    flags = [(number, scope, len(k["S"]), len(k["N"]), int("S062" in k["S"]), int("S036" in k["S"]))
             for (number, scope), k in sorted(union.items())]
    return {
        "inventory.csv": inventory(initial),
        "exposure.csv": csvtext("order findings frame scope original lost reclassified new unavailable changed pct flag", cases),
        "ranges.csv": csvtext("findings frame model original min max unavailable flagged Table14 Table15", bounds),
        "flags.csv": csvtext("finding scope sequential nested Table14 Table15", flags),
        "orders.csv": csvtext("order name leaves pipe_facing flagged diagnostic reference unscored", orders),
        "examples.csv": csvtext("order frame change unit", examples)}


def run():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mode", choices=("gate", "all", "verify"))
    ap.add_argument("--mutate", choices="orientation contact threshold coverage baseline".split())
    args = ap.parse_args()
    tests(args.mutate)
    models, src = archive(args.mutate)
    books = {k: Pages(path) for k, path in FILES.items()}
    check((ARC/"voynich_20261028/data/ZL3b-n.txt").read_bytes() == FILES["ZL3b"].read_bytes(), "ZL archive")
    initial = frames(books, list(range(75, 85)), True)
    checks = baseline(initial, args.mutate)
    sums = []
    for root, prefix, paths in [(ARC, "archive", [HERB, INK+"pairs.csv", INK+"sources.csv", MARKS,
                                  BATHS+"orders.csv", BATHS+"contacts.csv", "tools/guide.py", "docs/ORDRE_DES_PAGES.md"]),
                                (DL, "dl", [p.relative_to(DL) for p in FILES.values()])]:
        for path in paths:
            sums.append((prefix, str(path), hashlib.sha256((root/path).read_bytes()).hexdigest()))
    files = {"inputs.csv": extra_checks(initial), "sources.csv": csvtext("study path line label members scope", src),
             "digests.csv": csvtext("root file sha256", sums),
             "gate.csv": csvtext("frame reproduced expected", checks)}
    if args.mode != "gate":
        for name, body in files.items():
            check((OUT/name).read_bytes() == body.encode(), f"gate file changed {name}")
        files.update(sweep(models, books, initial))
    for name, body in files.items():
        if args.mode != "verify":
            (OUT/name).write_bytes(body.encode())
        else:
            check((OUT/name).read_bytes() == body.encode(), f"different {name}")
    print(args.mode, "passed", seq(sorted(files)))


if __name__ == "__main__":
    run()
