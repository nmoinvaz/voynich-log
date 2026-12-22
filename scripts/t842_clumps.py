"""T842. Do B's once-only words come in clumps on a line? Plan: results/t842/plan.md.

Usage: t842_clumps.py IVTFF_DIR OUTDIR fixture|power|gate|placebo|score
Words are exchanged within page, third of the page, paragraph line, line slot
and length.
"""
import collections
import hashlib
import json
import re
import sys
from math import comb
from multiprocessing import Pool
from pathlib import Path
from random import Random

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t806_tie as t

DRAWS, ALPHA, LOOSE, BAR, FLOOR = 999, .005, .05, .05, .03
SHARE, CLUMPS, PLAIN, LENGTHS = .06, 20, 200, 20
PASSES = 2  # unplanted copies the gate lets through
NAMES = sorted(t.FILES)
WORKERS = 3  # with the parent, four processes
COUNTS = {"ZL": (23128, 2913), "IT": (22797, 2855)}  # filed B words and once-only words
STATE = {}


def stream(label):
    return np.random.default_rng(Random(f"842:{label}").getrandbits(64))


def read(lines):
    """Type counts over all paragraph text, and each language's pages of (words, first, last, clean)."""
    types, pages, language = collections.Counter(), {}, None
    for line in lines:
        if m := t.HEADER.match(line):
            language = dict(re.findall(r"\$(\w)=(\w)", m[2])).get("L")
        elif m := t.LOCUS.match(line):
            words = [w for w, _ in t.parse(m[2])]
            types.update(words)
            if words:
                clean = not re.search(r"[\[?,]", re.sub(r"<[^>]*>", "", m[2]))
                pages.setdefault(language, {}).setdefault(m[1], []).append((words, "<%>" in m[2], "<$>" in m[2], clean))
    return types, {k: list(v.values()) for k, v in pages.items()}


def near(a, b):
    """Whether two different words are one glyph edit apart."""
    if abs(len(a) - len(b)) > 1:
        return False
    head = 0
    while head < min(len(a), len(b)) and a[head] == b[head]:
        head += 1
    if len(a) == len(b):
        return a[head + 1:] == b[head + 1:]
    short, long = sorted((a, b), key=len)
    return short[head:] == long[head + 1:]


def splits(word, common):
    return any(word[:i] in common and word[i:] in common for i in range(1, len(word)))


class Text:
    """One language of one reading: a word at every slot and the facts about each slot."""

    def __init__(self, types, pages, clean_only=False):
        self.types = types
        self.common = {w for w, n in types.items() if n >= 5}
        self.words, slots, self.lines = [], [], []
        for p, rows in enumerate(pages):
            for n, (words, first, last, clean) in enumerate(rows):
                if clean_only and not clean:
                    continue
                line = []
                for k, w in enumerate(words):
                    if any("?" in u for u in w):
                        continue
                    line.append(len(slots))
                    slot = 0 if k == 0 else 2 if k == len(words) - 1 else 1
                    slots.append((p, len(self.lines), n, k, first, last, slot, 3 * n // len(rows)))
                    self.words.append(w)
                self.lines.append((p, n, line))
        self.page, self.line, self.number, self.pos, self.first, self.last, self.slot, self.third = map(
            np.array, zip(*slots))
        once = [i for i, w in enumerate(self.words) if types[w] == 1]
        self.once = len(once)
        self.ids = np.full(len(self.words), -1, np.int32)
        self.ids[once] = np.arange(len(once))
        self.whole = np.array([not splits(self.words[i], self.common) for i in once])
        self.near = np.zeros((len(once), len(once)), bool)
        by_length = collections.defaultdict(list)
        for k, i in enumerate(once):
            by_length[len(self.words[i])].append((k, self.words[i]))
        for size, here in by_length.items():
            for k, a in here:
                for j, b in here + by_length.get(size + 1, []):
                    if j != k and near(a, b):
                        self.near[k, j] = self.near[j, k] = True
        self.length = np.array([min(max(len(w), 2), 8) for w in self.words])
        self.real = np.arange(len(self.words), dtype=np.int32)
        self.kinds = {}

    def pairs(self, kind):
        """Slot pairs: on a line, or between lines of one page or of neighboring pages."""
        if kind not in self.kinds:
            out, pos = [], self.pos
            numbered = {(p, n): line for p, n, line in self.lines}
            by_page = collections.defaultdict(list)
            for p, n, line in self.lines:
                by_page[p].append((n, line))
            for p, n, line in self.lines:
                if kind in ("line", "adjacent"):
                    wanted = (lambda d: d >= 2) if kind == "line" else (lambda d: d == 1)
                    out += [(i, j) for i in line for j in line if i < j and wanted(pos[j] - pos[i])]
                elif kind == "next page":
                    out += [(i, j) for i in line for j in numbered.get((p + 1, n), []) if abs(pos[i] - pos[j]) >= 2]
                else:
                    for m, other in by_page[p]:
                        if (m - n == 1 if kind == "next line" else m - n >= 4):
                            out += [(i, j) for i in line for j in other]
            self.kinds[kind] = np.array(out, np.int32).reshape(-1, 2).T
        return self.kinds[kind]

    def cells(self, arrangement):
        return np.unique(self.places() * 10 + self.length[arrangement], return_inverse=True)[1]

    def places(self):
        """A number for each slot's page, third, paragraph role and line slot."""
        return self.page * 1000 + self.third * 100 + self.first * 40 + self.last * 20 + self.slot

    def shuffles(self, arrangement, rng, draws):
        """Arrangements with words exchanged within cells."""
        cell = self.cells(arrangement)
        order = np.argsort(cell, kind="stable")
        out = np.empty((draws, len(cell)), np.int32)
        for d in range(draws):
            out[d, np.argsort(cell + rng.random(len(cell)) * .999999)] = arrangement[order]
        return out

    def count(self, arrangements, kind):
        """Per arrangement: once-only pairs apart, those of two unsplit words, and one-edit pairs."""
        i, j = self.pairs(kind)
        out = np.zeros((3, len(arrangements)))
        block = max(1, 20_000_000 // max(len(i), 1))
        for start in range(0, len(arrangements), block):
            ids = self.ids[arrangements[start:start + block]]
            a, b = ids[:, i], ids[:, j]
            row, col = np.nonzero((a >= 0) & (b >= 0))
            a, b = a[row, col], b[row, col]
            alike = self.near[a, b]
            for k, keep in enumerate((~alike, ~alike & self.whole[a] & self.whole[b], alike)):
                out[k, start:start + len(ids)] = np.bincount(row[keep], minlength=len(ids))
        return out

    def test(self, arrangement, rng, kind="line", draws=DRAWS):
        real = self.count(arrangement[None], kind)[:, 0]
        null = self.count(self.shuffles(arrangement, rng, draws), kind)
        mean = null.mean(1)
        p = lambda k: float((1 + np.sum(null[k] >= real[k])) / (1 + draws))
        ratio = lambda k: float(real[k] / mean[k] - 1) if mean[k] else 0.
        return {"X": int(real[0]), "E": float(mean[0]), "SD": float(null[0].std()), "R": ratio(0), "p": p(0),
                "Xu": int(real[1]), "Eu": float(mean[1]), "Ru": ratio(1), "pu": p(1),
                "X1": int(real[2]), "E1": float(mean[2]), "R1": ratio(2), "p1": p(2)}

    def brute(self, kind="line"):
        """X, Xu and X1 on the text as written, recounted from the words alone."""
        def distance(a, b):
            row = list(range(len(b) + 1))
            for n, u in enumerate(a, 1):
                last, row[0] = row[0], n
                for k, v in enumerate(b, 1):
                    last, row[k] = row[k], min(row[k] + 1, row[k - 1] + 1, last + (u != v))
            return row[-1]

        out = [0, 0, 0]
        for _, _, line in self.lines:
            for x, i in enumerate(line):
                for j in line[x + 1:]:
                    a, b = self.words[i], self.words[j]
                    gap = self.pos[j] - self.pos[i]
                    if self.types[a] != 1 or self.types[b] != 1 or not (gap >= 2 if kind == "line" else gap == 1):
                        continue
                    if distance(a, b) == 1:
                        out[2] += 1
                    else:
                        out[0] += 1
                        out[1] += not splits(a, self.common) and not splits(b, self.common)
        return out

    def clumped(self, rng):
        """A shuffled copy with SHARE of the once-only words moved beside another on a line."""
        out = self.shuffles(self.real, rng, 1)[0]
        cell, flag = self.cells(out), self.ids[out] >= 0
        by_line = collections.defaultdict(list)
        for i, line in enumerate(self.line):
            by_line[line].append(i)
        by_cell = collections.defaultdict(list)
        for i, c in enumerate(cell):
            by_cell[c].append(i)
        want, done, used = round(SHARE * flag.sum()), 0, set()
        for i in rng.permutation(np.flatnonzero(flag)):
            if done == want:
                break
            if i in used or not flag[i]:
                continue
            mates = [s for s in by_line[self.line[i]] if abs(self.pos[s] - self.pos[i]) >= 2 and not flag[s]]
            rng.shuffle(mates)
            for s in mates:
                donors = [d for d in by_cell[cell[s]] if flag[d] and self.line[d] != self.line[i] and d not in used]
                if donors:
                    d = donors[rng.integers(len(donors))]
                    out[s], out[d] = out[d], out[s]
                    flag[s], flag[d] = True, False
                    used |= {i, s}
                    done += 1
                    break
        t.check(done == want, f"plant moved {done} of {want}")
        return out

    def leaning(self, rng):
        """Words exchanged within a place so that each line leans to one length."""
        score = 2 * rng.standard_normal(len(self.lines))[self.line] + rng.standard_normal(len(self.words))
        length = np.array([len(w) for w in self.words])
        group = self.places()
        slots = np.lexsort((score, group))
        words = np.lexsort((rng.random(len(length)), length, group))
        out = np.empty(len(length), np.int32)
        out[slots] = words
        return out

    def lean(self, arrangement):
        """The share of length variance that lies between lines."""
        length = np.array([len(w) for w in self.words])[arrangement]
        means = np.bincount(self.line, length) / np.maximum(np.bincount(self.line), 1)
        return float(np.var(means[self.line]) / np.var(length))


def call(got):
    """One reading's share of the filed rule."""
    return got["p"] <= ALPHA and got["R"] >= BAR and got["Ru"] > 0


def verdict(rows, quiet=True):
    if not quiet:
        return "undecided"
    if all(call(g) for g in rows):
        return "supported"
    if all(g["p"] > LOOSE for g in rows) or all(g["R"] < FLOOR for g in rows):
        return "refuted"
    return "undecided"


def load(ivtff, name):
    raw = (ivtff / t.FILES[name]).read_bytes()
    types, pages = read(raw.decode("latin-1").splitlines())
    return types, pages, hashlib.sha256(raw).hexdigest()


def start(ivtff):
    for name in NAMES:
        types, pages, _ = load(ivtff, name)
        text = Text(types, pages["B"])
        t.check((len(text.words), text.once) == COUNTS[name], f"{name}: {len(text.words)} words, {text.once} once-only")
        STATE[name] = text


def one(task):
    name, arm, run = task
    text, rng = STATE[name], stream(f"{name} {arm} {run}")
    if arm == "clumps":
        copy = text.clumped(rng)
    elif arm == "length":
        copy = text.leaning(rng)
    else:
        copy = text.shuffles(text.real, rng, 1)[0]
    got = text.test(copy, rng)
    if arm == "length":
        got["lean"] = text.lean(copy)
        got["lean shuffled"] = text.lean(text.shuffles(text.real, rng, 1)[0])
    return got


def gate(ivtff, out):
    result = {"draws": DRAWS, "share": SHARE, "pass": True}
    start(ivtff)
    with Pool(WORKERS, start, (ivtff,)) as pool:
        for name in NAMES:
            text = STATE[name]
            cell = text.cells(text.real)
            _, inverse = np.unique(cell[text.ids >= 0], return_inverse=True)
            size, rare = np.bincount(cell), np.bincount(cell, text.ids >= 0)
            movable = (text.ids >= 0) & (rare[cell] < size[cell])
            result[name] = {"words": len(text.words), "once": text.once, "once that can move": int(movable.sum()),
                            "once unsplit": int(text.whole.sum()), "arms": {}}
            for arm, runs in (("clumps", CLUMPS), ("nothing", PLAIN), ("length", LENGTHS)):
                got = pool.map(one, [(name, arm, run) for run in range(runs)])
                row = {"runs": runs, "supported": sum(map(call, got)), "p at most .005": sum(g["p"] <= ALPHA for g in got),
                       "R at least .05": sum(g["R"] >= BAR for g in got), "Ru over 0": sum(g["Ru"] > 0 for g in got)}
                for key in [k for k in ("E", "SD", "R", "Ru", "lean", "lean shuffled") if k in got[0]]:
                    row[key] = float(np.mean([g[key] for g in got]))
                row["R range"] = [min(g["R"] for g in got), max(g["R"] for g in got)]
                row["pass"] = {"clumps": row["supported"] >= 18,
                               "nothing": row["supported"] <= PASSES and row["p at most .005"] <= 5,
                               "length": row["supported"] == 0}[arm]
                result["pass"] &= row["pass"]
                result[name]["arms"][arm] = row
                print(name, arm, json.dumps(row), flush=True)
    print("gate", "pass" if result["pass"] else "FAIL")
    t.save(out, "gate", result)


def placebo(ivtff, out):
    result = {"quiet": True}
    for name in NAMES:
        types, pages, _ = load(ivtff, name)
        text = Text(types, pages["B"])
        got = text.test(text.real, stream(f"{name} placebo"), "next page")
        result[name] = got | {"pairs": int(text.pairs("next page").shape[1])}
        result["quiet"] &= got["p"] > ALPHA
        print(name, {k: round(v, 4) for k, v in got.items()})
    print("quiet", result["quiet"])
    t.save(out, "placebo", result)


def score(ivtff, out):
    gate = json.loads((out / "gate.json").read_text())
    quiet = json.loads((out / "placebo.json").read_text())["quiet"]
    t.check(gate["pass"], "the gate has not passed")
    result = {"input": {}, "main": {}, "beside": {}}
    for name in NAMES:
        types, pages, digest = load(ivtff, name)
        text = Text(types, pages["B"])
        t.check((len(text.words), text.once) == COUNTS[name], f"{name}: counts moved")
        result["input"][name] = {"file": t.FILES[name], "sha256": digest}
        got = text.test(text.real, stream(f"{name} score"))
        recount = text.brute()
        t.check(recount == [got["X"], got["Xu"], got["X1"]], f"recount {recount}")
        result["main"][name] = got | {"call": bool(call(got)), "recount": recount}
        print(name, "main", json.dumps(result["main"][name]), flush=True)
        rows = {kind: text.test(text.real, stream(f"{name} {kind}"), kind)
                for kind in ("adjacent", "next line", "4 or more lines apart")}
        if name == "ZL":
            clean = Text(types, pages["B"], clean_only=True)
            rows["lines without doubt marks"] = clean.test(clean.real, stream(f"{name} clean")) | {
                "lines": len(clean.lines), "once": clean.once}
        other = Text(types, pages["A"])
        rows["Currier A"] = other.test(other.real, stream(f"{name} A")) | {"once": other.once, "words": len(other.words)}
        result["beside"][name] = rows
        for label, row in rows.items():
            print(name, label, json.dumps(row), flush=True)
    rows = [result["main"][name] for name in NAMES]
    result["placebo quiet"] = quiet
    result["verdict"] = verdict(rows, quiet)
    print("verdict", result["verdict"])
    t.save(out, "score", result)


HAND = ["<f1r>      <! $L=B>",
        "<f1r.1,@P0>   <%>aaa.ok.bbbb.ok.eeeee",   # three pairs apart, all unsplit
        "<f1r.2,+P0>   ol.xyz.xyd.ol.xya",          # two one-edit pairs apart
        "<f1r.3,+P0>   okol.ok.rrr",                # one pair apart, one word split
        "<f1r.4,+P0>   mmm.nnn.ok",                 # adjacent only
        "<f1r.5,=Pt>   ok.ol.ok.ol.ok.ol<$>"]


def made(rng, kind, pages=40, lines=20):
    """Ten-word lines of repeated words, with once-only words placed as `kind` says."""
    def word(letters, size):
        return "".join(rng.choice(letters) for _ in range(size))

    common = sorted({word("odklty", size) for size in (2, 3, 4, 5, 6) for _ in range(20)})
    short = [w for w in common if len(w) <= 3]
    seen = set(common)

    def once(split):
        while True:
            w = rng.choice(short) + rng.choice(short) if split else word("abefgijmruvwxz", rng.randint(4, 6))
            if w not in seen:
                seen.add(w)
                return w

    out = []
    for p in range(1, pages + 1):
        out.append(f"<f{p}r>      <! $L=B>")
        for n in range(1, lines + 1):
            words = [rng.choice(common) for _ in range(10)]
            clump = rng.random() < .25
            if kind == "nothing":
                for k in range(10):
                    if rng.random() < .1:
                        words[k] = once(False)
            elif kind == "clumps" and clump:
                for k in (1, 4, 7):
                    words[k] = once(False)
            elif kind == "adjacent" and clump:
                k = rng.randrange(9)
                words[k], words[k + 1] = once(False), once(False)
            elif kind == "split clumps":
                if clump:
                    for k in (1, 4, 7):
                        words[k] = once(True)
                elif rng.random() < .5:
                    words[rng.randrange(10)] = once(False)
            out.append(f"<f{p}r.{n},@P0>   " + ".".join(words))
    return out


def fixture(ivtff, out):
    types, pages = read(HAND)
    text = Text(types, pages["B"])
    got = text.test(text.real, stream("hand"), draws=20)
    t.check([got["X"], got["Xu"], got["X1"]] == [4, 3, 2] == text.brute(), f"hand line count {got} {text.brute()}")
    t.check(text.count(text.real[None], "adjacent")[:, 0].tolist() == [1, 1, 1] and text.brute("adjacent") == [1, 1, 1],
            f"hand adjacent count {text.brute('adjacent')}")
    for a, b, want in (("abc", "abd", True), ("abc", "ab", True), ("abc", "xabc", True), ("abc", "acb", False),
                       ("abc", "a", False), ("abcd", "abdc", False)):
        t.check(near(tuple(a), tuple(b)) == want, f"near {a} {b}")
    t.check([int(text.third[text.line == n][0]) for n in range(5)] == [0, 0, 1, 1, 2], "page thirds")
    result = {"hand": got}
    for kind, want in (("clumps", "supported"), ("nothing", "refuted"), ("adjacent", "refuted"),
                       ("split clumps", "undecided")):
        types, pages = read(made(Random(f"842:{kind}"), kind))
        text = Text(types, pages["B"])
        got = text.test(text.real, stream(f"fixture {kind}"))
        t.check([got["X"], got["Xu"], got["X1"]] == text.brute(), f"{kind}: recount {text.brute()}")
        for draw in text.shuffles(text.real, stream(f"keep {kind}"), 3):
            t.check(np.array_equal(text.cells(draw), text.cells(text.real)), "a shuffle left its cells")
        result[kind] = got | {"verdict": verdict([got])}
        print(kind, json.dumps(result[kind]))
        t.check(result[kind]["verdict"] == want, f"{kind}: {result[kind]['verdict']}")
    t.check(result["split clumps"]["R"] >= BAR and result["split clumps"]["p"] <= ALPHA, "the split arm has no clumps")
    base = {"p": .001, "R": .06, "Ru": .02}
    for rows, quiet, want in (([base, base], True, "supported"), ([base, base], False, "undecided"),
                              ([base, base | {"Ru": 0}], True, "undecided"), ([base, base | {"R": .04}], True, "undecided"),
                              ([base | {"R": .02}, base | {"R": .02}], True, "refuted"),
                              ([base | {"p": .2}, base | {"p": .06}], True, "refuted"),
                              ([base | {"p": .2}, base], True, "undecided")):
        t.check(verdict(rows, quiet) == want, f"rule: {rows} {quiet}")
    t.save(out, "fixture", result)
    print("fixture pass")


def power(ivtff, out):
    """How often one planted shuffled copy is supported, on runs of its own."""
    result = {"runs": PLAIN}
    with Pool(WORKERS, start, (ivtff,)) as pool:
        for name in NAMES:
            got = pool.map(one, [(name, "clumps", f"power {run}") for run in range(PLAIN)])
            q = float(np.mean([call(g) for g in got]))
            short = sum(comb(CLUMPS, k) * q ** k * (1 - q) ** (CLUMPS - k) for k in range(18))
            result[name] = {"supported share": q, "chance the clump arm fails": short,
                            "R": float(np.mean([g["R"] for g in got]))}
            print(name, {k: round(v, 4) for k, v in result[name].items()})
    t.save(out, "power", result)


def main():
    modes = {"fixture": fixture, "power": power, "gate": gate, "placebo": placebo, "score": score}
    t.check(len(sys.argv) == 4 and sys.argv[3] in modes, __doc__)
    ivtff, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    modes[sys.argv[3]](ivtff, out)


if __name__ == "__main__":
    main()
