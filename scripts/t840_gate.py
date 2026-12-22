"""Reconcile label inventories after verifying the original word selection."""
from collections import defaultdict
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from random import Random
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t409_label_closers as original
from t824_gate import require, table

OUT = HERE.parent / "results/t840"
CLASSES = ("duplicate", "missing", "unreadable", "different", "identical")
TARGETS = {"ZL3b":1072, "IT2a":945}


def save(name, header, rows):
    data = table(header, rows)
    path = OUT / (name + ".csv")
    if "--verify" in sys.argv:
        require(path.read_bytes() == data, "replay " + name)
    else:
        path.write_bytes(data)


@dataclass(frozen=True)
class Label:
    pieces: tuple
    comma: bool

    @property
    def letters(self):
        return "".join(self.pieces)

    def eligible(self):
        for piece in self.pieces:
            if re.fullmatch("[a-z]+", piece):
                glyphs = tuple(original.G.findall(piece))
                if len(glyphs) >= 2:
                    yield glyphs


EXTRA = re.compile(r"<(f\w+)\.(\d+),[/!](L)\w*>\s*(.*)")
OMITTED = {"ZL3b": ("fRos", 110, "/L0"), "IT2a": ("f89v2", 26, "!Lf")}


def parse(lines, excluded=None, admit=False):
    labels, words = defaultdict(list), []
    for line in lines:
        m = original.LOC.match(line)
        extra = not m and EXTRA.match(line)
        if extra:
            m = extra
        if not m or m[3] != "L":
            require(not re.match(r"^<f\w+\.\d+,[^A-Z]?L\w*>", line), "unparsed L locus")
            continue
        text = re.sub(r"<!.*?>", "", m[4])
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = text.replace("<->", ".").replace("{", "").replace("}", "")
        text = re.sub(r"<[^>]*>", "", text)
        label = Label(tuple(filter(None, re.split("[.,]", text))), "," in text)
        if extra:
            require(excluded is not None, "unexpected locator")
            excluded.append((m[1], int(m[2]), line.split(",")[1].split(">")[0], label))
            if not admit:
                continue
        labels[m[1], int(m[2])].append(label)
        words.extend((m[1], "L", g) for g in label.eligible())
    return labels, words


def inventory(path):
    omitted = []
    with path.open(encoding="utf-8", errors="replace") as f:
        labels, words = parse(f, omitted)
    require([r[:3] for r in omitted] == [OMITTED[path.name.split("-")[0]]], "locator list")
    reference = [w for w in original.words(path) if w[1] == "L"]
    require(words == reference, "ordered T409 inventory " + path.name)
    return labels, len(words), omitted


def category(a, b):
    if max(len(a), len(b)) > 1:
        return "duplicate"
    if not a or not b:
        return "missing"
    u, v = a[0].letters, b[0].letters
    if not all(re.fullmatch("[a-z]+", s) for s in (u, v)):
        return "unreadable"
    return "identical" if u == v else "different"


def counts(group):
    pieces = [p for label in group for p in label.pieces]
    good = [p for p in pieces if re.fullmatch("[a-z]+", p)]
    short = sum(len(original.G.findall(p)) == 1 for p in good)
    return (len(pieces), len(pieces) - len(good), short, len(good) - short)


@dataclass(frozen=True)
class Entry:
    key: tuple
    group: str
    comma: bool
    left: tuple
    right: tuple

    def delta(self, i=-1):
        return self.left[i] - self.right[i]


def compare(a, b):
    rows = []
    for k in sorted(a.keys() | b.keys()):
        u, v = a.get(k, []), b.get(k, [])
        row = Entry(k, category(u, v), any(lab.comma for lab in u+v), counts(u), counts(v))
        require(row.delta() == row.delta(0)-row.delta(1)-row.delta(2), "filter identity")
        rows.append(row)
    return rows


def totals(rows):
    return {c:sum(r.delta() for r in rows if r.group == c) for c in CLASSES}


def decision(d):
    return "supported" if d >= 64 else "refuted"


def toy():
    # Record number, two lists of label readings, class, eligible and raw deltas.
    return [
        (1, ["ch.sh"], ["chsh"], "identical", -1, 1),
        (2, ["chsh"], ["ch.sh"], "identical", 1, -1),
        (3, ["aa,bb"], ["aabb"], "identical", 1, 1),
        (4, ["ccdd"], ["cc.dd"], "identical", -1, -1),
        (5, ["ab.!"], ["ab.cd"], "unreadable", -1, 0),
        (6, ["ab.cd"], ["ab.?"], "unreadable", 1, 0),
        (7, [""], ["."], "unreadable", 0, 0),
        (8, ["ab.de"], ["abcd"], "different", 1, 1),
        (9, ["abcd"], ["ab.de"], "different", -1, -1),
        (10, ["aa", "bb"], ["aabb"], "duplicate", 1, 1),
        (11, ["aabb"], ["aa", "bb"], "duplicate", -1, -1),
        (12, ["{[aa:dd]}<->bb<!,,>"], ["aa.bb"], "identical", 0, 0),
    ]


def trials():
    rng = Random(840)
    results = []
    for trial in range(1, 21):
        for divided, absent in ((80, 47), (47, 80)):
            cases = toy()
            for i in range(127):
                if i < divided:
                    cases.append((100+i, ["ab.ef"], ["abef"], "identical", 1, 1))
                else:
                    cases.append((100+i, ["ab"], [], "missing", 1, 1))
            sides = []
            for side in (1, 2):
                lines = [f"<f1r.{r[0]},@L0> {w}" for r in cases for w in r[side]]
                rng.shuffle(lines)
                sides.append(parse(lines)[0])
            for sign in (1, -1):
                a, b = sides[::sign]
                rows = compare(a, b)
                expected = {i:(group, sign*d, sign*raw, i == 3) for i, _, _, group, d, raw in cases}
                if "--mutate=filter" in sys.argv:
                    expected[1] = ("identical", sign, sign, False)
                actual = {r.key[1]:(r.group, r.delta(), r.delta(0), r.comma) for r in rows}
                require(actual == expected, "toy class, filter or comma")
                target = dict.fromkeys(CLASSES, 0)
                target.update(identical=sign*divided, missing=sign*absent)
                components = totals(rows)
                require(components == target, "planted decomposition")
                d = components["identical"]
                verdict = decision(d)
                want = "supported" if sign == 1 and divided == 80 else "refuted"
                require(verdict == want, "planted decision")
                results.append([trial, divided, sign, *components.values(), verdict])
    require(decision(63) == "refuted" and decision(64) == "supported", "threshold")
    save("trials", "trial planted_division sign " + " ".join(CLASSES) + " decision", results)


def gate(repo):
    trials()
    skipped = []
    lines = ["<f1r.1,/L0> aa.b", "<f1r.2,!Lf> bb.cc"]
    require(not parse(lines, skipped)[1] and len(skipped) == 2 and
            len(parse(lines, [], True)[1]) == 3, "locator gate")
    results = []
    for name, expected in TARGETS.items():
        path = repo / "voynich_20261028/data" / (name+"-n.txt")
        labels, n, _ = inventory(path)
        require(n == expected, "T409 count " + name)
        rows = compare(labels, labels)
        require(all(r.left == r.right for r in rows) and not any(totals(rows).values()),
                "self-copy")
        results.append([name, n, "exact", *totals(rows).values(), sha256(path.read_bytes()).hexdigest()])
        print(name, n, "pass")
    save("gate", "reading words T409_order " + " ".join(CLASSES) + " sha256", results)


if __name__ == "__main__":
    gate(Path(sys.argv[1]))
