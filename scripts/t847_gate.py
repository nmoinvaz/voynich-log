"""Freeze equal-count lines and check word span comparisons on known offsets."""
from collections import Counter
from hashlib import sha256
from itertools import accumulate, pairwise
from pathlib import Path
from random import Random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from t659_final import ends, gc, glyphs, read
from t824_gate import require, table

OUT = HERE.parent / "results/t847"
NAMES = ("ZL3b", "IT2a", "GC2a")


def save(name, header, rows):
    data = table(header, rows)
    path = OUT / (name + ".csv")
    if "--verify" in sys.argv:
        require(path.read_bytes() == data, "replay " + name)
    else:
        path.write_bytes(data)


def sources(repo, dl):
    gc.shares.old.vx.setup(repo, dl)
    mapping = gc.mapping.tables()["GC"]
    gc.fixture(mapping)
    raw, info = {}, []
    for name in NAMES:
        base = dl / "ivtff" if name == "GC2a" else repo / "voynich_20261028/data"
        path = base / (name + "-n.txt")
        meta, raw[name] = read(path, mapping if name == "GC2a" else None)
        info.append([name, sha256(path.read_bytes()).hexdigest()])
        if name == "ZL3b":
            lang = {p: h["L"] for p, h in meta.items() if h.get("L") in ("A", "B")}
    keys = []
    for k, words in raw["ZL3b"].items():
        if k[0] not in lang or not words:
            continue
        triple = [raw[n].get(k, ()) for n in NAMES]
        if len({len(seq) for seq in triple}) == 1:
            keys.append([*k, lang[k[0]], len(words), int(ends.included(triple))])
    for sec, n, kept in (("A", 850, 808), ("B", 1110, 1068)):
        rows = [r for r in keys if r[2] == sec]
        require((len(rows), sum(r[-1] for r in rows)) == (n, kept), "parent " + sec)
    return raw, info, keys


def parse(words):
    if not words or not all(words):
        return None
    tokens = [glyphs(w) for w in words]
    return tuple(g for token in tokens for g in token), tuple(accumulate(map(len, tokens), initial=0))


def assess(left, right):
    if len(left) != len(right):
        return "count", ()
    a, b = parse(left), parse(right)
    if not a or not b:
        return ("both_unreadable" if not a and not b else
                "left_unreadable" if not a else "right_unreadable"), ()
    if a[0] != b[0]:
        return "stream", ()
    x, y = a[1], b[1]
    changes = tuple((i, u, v, r, s) for i, ((u, v), (r, s)) in
                    enumerate(zip(pairwise(x), pairwise(y))) if (u, v) != (r, s))
    if not changes:
        return "same", ()
    # Between shared cuts equal local token counts preserve the running index.
    balanced = any(x.index(c) != y.index(c) for c in set(x).intersection(y))
    return ("balanced" if balanced else "shift"), changes


def flag(n, slots):
    return 100*n > slots


def toys():
    require(parse(["ckhy", "sh", "cth"]) == (("ckh", "y", "sh", "cth"), (0, 2, 3, 4)),
            "compound units")
    require(assess(["ac", "hy"], ["a", "chy"])[0] == "stream", "cross-cut compound")
    require(assess(["aa", "b", "c"], ["a", "a", "bc"]) ==
            ("balanced", ((0, 0, 2, 0, 1), (1, 2, 3, 1, 2), (2, 3, 4, 2, 4))),
            "split and merge")
    require(assess(["cha", "bb"], ["ch", "abb"]) ==
            ("shift", ((0, 0, 2, 0, 1), (1, 2, 4, 1, 4))), "shift")
    require(assess(["ab"], ["xy"])[0] == "stream" and
            assess([None], ["b"])[0] == "left_unreadable" and
            assess(["ab"], ["a", "b"])[0] == "count", "exclusions")
    random = Random(847)
    results = []
    for trial in range(1, 21):
        for n in (5, 6):
            lines = list(range(100))
            random.shuffle(lines)
            targets = {k: random.randrange(9) for k in lines[:n]}
            for reverse in (0, 1):
                observed, expected = set(), set()
                for k in lines:
                    a = ["aa"] * 10
                    b = a.copy()
                    if k in targets:
                        j = targets[k]
                        b[j:j+2] = ["aaa", "a"]
                        t = 2*j
                        for slot, u, v, r, s in ((j,t,t+2,t,t+3), (j+1,t+2,t+4,t+3,t+4)):
                            coords = (r,s,u,v) if reverse else (u,v,r,s)
                            expected.add((k,slot,*coords))
                    kind, changes = assess(b, a) if reverse else assess(a, b)
                    require(kind == ("shift" if k in targets else "same"), "plant kind")
                    observed.update((k,*row) for row in changes)
                if "--mutate=boundary" in sys.argv:
                    observed.remove(min(observed))
                require(observed == expected and len(observed) == 2*n, "plant offsets")
                require(flag(len(observed), 1000) == (n == 6), "strict threshold")
                results.append([trial, n, reverse, 1000, len(observed), int(flag(len(observed), 1000))])
    save("trials", "trial cuts reverse slots changed flag", results)


def gate(repo, dl):
    toys()
    raw, info, keys = sources(repo, dl)
    summary = []
    for name in NAMES:
        for sample in ("T653", "T709"):
            count = Counter()
            for page, num, _, n, retained in keys:
                if sample == "T653" and not retained:
                    continue
                words = raw[name][page, num]
                kind, changes = assess(words, words)
                require(not changes and kind == ("same" if all(words) else "both_unreadable"),
                        "self-copy " + name)
                count["parent"] += 1
                if kind == "same":
                    count["lines"] += 1
                    count["slots"] += n
            summary.append([name, sample, count["parent"], count["lines"], count["slots"], 0])
    save("gate", "reading sample lines readable slots mismatches", summary)
    save("parents", "page number section slots T653", keys)
    save("sources", "reading sha256", info)
    print((OUT / "gate.csv").read_text())


if __name__ == "__main__":
    gate(Path(sys.argv[1]), Path(sys.argv[4]))
