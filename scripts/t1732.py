"""T1732: T1729's test with the words of each line matched by minimum-edit alignment.

Method: results/t1732/plan.md. Loader, strata, statistic, null and plants are T1729's and T1712's,
imported unedited. The witness loader, the alignment, the counts and the seeds are replaced here.

Usage: t1732.py check | align|control|calibration|forecast|score DL [--out DIR]
"""
import json
import random
import re
import sys
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1600  # noqa: E402
import t442_load  # noqa: E402
import t1663  # noqa: E402
import t1696  # noqa: E402
import t1712  # noqa: E402
import t1729  # noqa: E402

SHA = {
    "scripts/t1729.py": "87412ea5f9ba0539c53c0cf6870e755629bd6a30f4127534f77adbeb0548e4a3",
    "results/t1729/alignment.json": "cf98bb32050d762f10d71aab79bfe119cbaa2de7fa9769d43dc488312adc3938",
}
NAME, WITNESSES, ALL_KINDS = t1729.NAME, t1729.WITNESSES, t1729.ALL_KINDS
position_rule, four_word_witness = t1729.classify, t1729.read_witness


def locus_words(raw_lines, table, locators):
    """{(page, locus number): words} of paragraph loci of any length, an unreadable word as None."""
    out = {}
    for raw in raw_lines:
        m = t1600.LOCUS.match(raw.rstrip("\n"))
        if not m or m[3] not in locators or not m[4].startswith("P"):
            continue
        words = []
        for units in t1600.iv.tokens(m[5])[0]:
            native = re.sub(r"@\d{3};", "@", "".join(units))
            word = t1600.iv.eva_word(units, table) if table else "".join(units)
            word = word.replace("'", "")
            words.append(None if "?" in word or "?" in native or "!" in native else word)
        key = (m[1], int(m[2]))
        if key in out:
            raise ValueError(f"{key}: locus twice")
        out[key] = words
    return out


def read_witness(dl, name):
    path = Path(dl) / "ivtff" / f"{name}-n.txt"
    if t1663.sha(path) != (t1729.ZL_SHA if name == "ZL3b" else t1663.SHA[name]):
        raise SystemExit(f"{name}: unexpected SHA-256")
    table = t442_load.tables()["GC"] if name == "GC2a" else None
    raw = path.read_text(encoding="utf-8").splitlines(keepends=True)
    out = locus_words(raw, table, t1729.ANY_LOCATOR)
    if {k: v for k, v in out.items() if len(v) >= 4} != t1729.locus_lines(raw, table, t1729.ANY_LOCATOR):
        raise ValueError(f"{name}: words differ from T1729's loader")
    return out


def same(a, b):
    return a is not None and a == b


def align(ref, wit):
    """The witness position paired with each word of ref, or None, in a minimum-edit alignment."""
    n, m = len(ref), len(wit)
    cost = [[0] * (m + 1) for _ in range(n + 1)]  # of aligning what is left from (i, j)
    for i in range(n, -1, -1):
        for j in range(m, -1, -1):
            if i == n or j == m:
                cost[i][j] = n - i + m - j
            else:
                cost[i][j] = min(cost[i + 1][j + 1] + (not same(ref[i], wit[j])),
                                 cost[i + 1][j] + 1, cost[i][j + 1] + 1)
    pairs, i, j = [None] * n, 0, 0
    while i < n and j < m:
        if cost[i][j] == cost[i + 1][j + 1] + (not same(ref[i], wit[j])):
            pairs[i], i, j = j, i + 1, j + 1
        elif cost[i][j] == cost[i + 1][j] + 1:
            i += 1
        else:
            j += 1
    return pairs


def reads_alike(words, other):
    """For each word of an IT2a line, whether the witness line pairs it with the identical word."""
    return [j is not None and same(word, other[j]) for word, j in zip(words, align(words, other))]


def classify(words, others):
    """(kind of each readable word of an IT2a line, which witnesses lack the locus)."""
    places = [j for j, w in enumerate(words) if w is not None]
    why = {name: "absent" if o is None else None for name, o in others.items()}
    if any(why.values()):
        return ["unaligned"] * len(places), why
    alike = [reads_alike(words, o) for o in others.values()]
    return ["consensus" if all(a[j] for a in alike) else "disagree" for j in places], why


def twin_places(words, index):
    """Word positions of an IT2a line's mid-line twin tokens."""
    places = [j for j, w in enumerate(words) if w is not None]
    return [j for j in places[1:-1] if words[j] in index]


def record(data):
    lines = dict.fromkeys(["total", "in all three", "in all three, same word count",
                           *(f"{n} {why}" for n in WITNESSES for why in ("absent", "other word count"))], 0)
    tokens = dict.fromkeys(["on lines with the same word count", "on lines with other word counts"], 0)
    agree = dict.fromkeys(WITNESSES, 0)
    by_position = 0
    old = {name: four_word_witness(data.dl, name) for name in WITNESSES}
    for key, words, why in data.lines:
        others = {n: data.witnesses[n].get(key) for n in WITNESSES}
        places = [j for j, w in enumerate(words) if w is not None]
        old_kinds, _ = position_rule(words, {n: old[n].get(key) for n in WITNESSES})
        by_position += sum(kind == "consensus" and words[j] in data.index
                           for j, kind in zip(places[1:-1], old_kinds[1:-1]))
        lines["total"] += 1
        for name, other in others.items():
            lines[f"{name} absent"] += other is None
            lines[f"{name} other word count"] += other is not None and len(other) != len(words)
        if any(why.values()):
            continue
        equal = all(len(o) == len(words) for o in others.values())
        lines["in all three"] += 1
        lines["in all three, same word count"] += equal
        alike = {name: reads_alike(words, o) for name, o in others.items()}
        for j in twin_places(words, data.index):
            for name in WITNESSES:
                agree[name] += alike[name][j]
            if all(a[j] for a in alike.values()):
                tokens["on lines with the same word count" if equal
                       else "on lines with other word counts"] += 1
    before = json.loads((ROOT / "results/t1729/alignment.json").read_text(encoding="utf-8"))
    if by_position != before["tokens"]["consensus"]:
        raise ValueError("T1729's rule no longer gives T1729's tokens")
    kinds = [row[4] for row in data.stream]
    consensus = {"total": kinds.count("consensus"), **tokens}
    if sum(tokens.values()) != consensus["total"]:
        raise ValueError("the counts of consensus tokens differ")
    files = {NAME: {"paragraph_lines": len(data.lines), "twin_tokens": len(kinds)}}
    for name in WITNESSES:
        rows = [[w for w in words if w is not None] for words in data.witnesses[name].values()]
        rows = [r for r in rows if len(r) >= 4]
        files[name] = {"paragraph_lines": len(rows),
                       "twin_tokens": sum(w in data.index for r in rows for w in r[1:-1]),
                       "IT2a_twin_tokens_it_reads_alike": agree[name]}
    for row in files.values():
        row["share_kept"] = consensus["total"] / row["twin_tokens"]
    classes = {}
    for _, cls, key, _, kind in data.stream:
        row = classes.setdefault(f"class {cls} language {key[0]}", {"tokens": 0, "consensus": 0})
        row["tokens"] += 1
        row["consensus"] += kind == "consensus"
    if t1696.cells_record(data.design(ALL_KINDS)) != t1663.load_json(ROOT / "results" / "t1696",
                                                                     "cells_IT2a.json"):
        raise ValueError("T1696's committed cells are not reproduced from all tokens")
    cells = t1696.cells_record(data.design(("consensus",)))
    del cells["page_classes"]
    return {"lines": lines,
            "tokens": {"IT2a": len(kinds), "on lines in all three": len(kinds) - kinds.count("unaligned"),
                       **{k: kinds.count(k) for k in ALL_KINDS}},
            "consensus_tokens": consensus, "t1729_rule_tokens": by_position, "files": files,
            "class_language": classes, "consensus_cells": cells,
            "abstain": not cells["products"].get("all")}


class Data(t1729.Data):
    def __init__(self, dl):
        super().__init__(dl)
        self.dl = dl


def setup():
    for name, digest in SHA.items():
        if t1663.sha(ROOT / name) != digest:
            raise SystemExit(f"{name}: unexpected SHA-256")
    t1729.setup()


def patch():
    t1729.classify, t1729.read_witness, t1729.record, t1729.Data = classify, read_witness, record, Data
    t1712.NULL_SEED, t1712.CALIBRATION_SEED = 1732, 17321
    t1712.FORECAST_SEED, t1712.CONTROL_SEED = 17322, 17323


def run_control(dl, out):
    design = t1729.committed(dl, out).design(("consensus",))
    rows = t1712.record(t1712.arm(design, t1712.CONTROL_SEED, t1712.DRAWS, t1696.coin_leans))
    t1696.dump(out, f"control_{NAME}.json",
               {**rows, "need": t1712.NEED_DRAWS, "pass": rows["below_alpha"] >= t1712.NEED_DRAWS})


def least_cost(ref, wit):
    @cache
    def left(i, j):
        if i == len(ref) or j == len(wit):
            return len(ref) - i + len(wit) - j
        return min(left(i + 1, j + 1) + (not same(ref[i], wit[j])), left(i + 1, j) + 1, left(i, j + 1) + 1)
    return left(0, 0)


def check():
    t1729.check()
    setup()
    for ref, wit, want in [("aa", "a", [0, None]), ("a", "aa", [0]), ("ab", "ba", [0, 1]),
                           ("xab", "ab", [None, 0, 1]), ("abc", "xc", [0, None, 1]), ("ab", "", [None, None]),
                           ("abcd", "abxcd", [0, 1, 3, 4])]:
        got = align(list(ref), list(wit))
        assert got == want, (ref, wit, got)
    assert align([None, "b"], [None, "b"]) == [0, 1]
    assert reads_alike([None, "b"], [None, "b"]) == [False, True]
    rng = random.Random(3)
    for _ in range(3000):
        ref, wit = ([rng.choice(["a", "b", "c", None]) for _ in range(rng.randrange(7))] for _ in range(2))
        pairs = align(ref, wit)
        used = [j for j in pairs if j is not None]
        assert used == sorted(set(used))
        subs = sum(not same(ref[i], wit[j]) for i, j in enumerate(pairs) if j is not None)
        assert subs + len(ref) + len(wit) - 2 * len(used) == least_cost(ref, wit), (ref, wit, pairs)
    words = ["a", "chedy", None, "daiin", "b"]
    kinds, why = classify(words, {"x": list(words), "y": ["a", "che", "dy", "z", "daiin", "b"]})
    assert kinds == ["consensus", "disagree", "consensus", "consensus"] and not any(why.values()), kinds
    kinds, why = classify(words, {"x": None, "y": ["a"]})
    assert kinds == ["unaligned"] * 4 and why == {"x": "absent", "y": None}
    got = locus_words(["<f1r.2,+P0>  a.che?y<->b\n", "<f1r.3,*P0>  a.b\n", "<f1r.4,@Lc>  a.b\n"], None, "@+")
    assert got == {("f1r", 2): ["a", None, "b"]}, got
    assert twin_places(["x", None, "y", "x", "x"], {"x": 1}) == [3]
    print("t1732 check passed")


def main():
    t1696.below_normal()
    args = sys.argv[1:]
    out = ROOT / "results" / "t1732"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()  # T1729's own checks run on its unpatched rule
    phase, dl = args
    setup()
    patch()
    if phase == "align":
        t1729.run_align(dl, out)
    elif phase == "control":
        run_control(dl, out)
    elif phase in ("calibration", "forecast"):
        t1712.require(out, "control" if phase == "calibration" else "calibration", NAME)
        t1729.run_gate(phase, dl, out)
    elif phase == "score":
        for gate in ("calibration", "forecast"):
            t1712.require(out, gate, NAME)
        t1729.run_score(dl, out)
    else:
        raise SystemExit(f"unknown phase {phase}")


if __name__ == "__main__":
    main()
