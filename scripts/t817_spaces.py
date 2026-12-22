"""T817. Does the T806 length tie survive without ZL's doubtful spaces? Plan: results/t817/plan.md.

Usage: t817_spaces.py IVTFF_DIR OUTDIR fixture|gate|score
T806's statistic is used unedited. A pair counts only if every space between its words is certain.
"""
import json
import re
import sys
from pathlib import Path
from random import Random

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t806_tie as t

SEED, RUNS, FLOOR, MATCH = 817, 200, .0475, .07  # FLOOR is half of T806's ZL E1


def parse(text):
    """t806's parse, with a flag on each word followed by a doubtful space."""
    plain = re.sub(r"<!.*?>", "", text).replace("<~>", "<->")
    plain = re.sub(r"<(?!->)[^>]*>", "", plain)
    plain = re.sub(r"\[([^:\]]*):[^\]]*\]", lambda m: m[1] or "'", plain)
    flags = []
    for segment in (s for s in (s.strip(" .,") for s in plain.split("<->")) if s):
        flags += ["." not in sep for sep in re.findall(r"[.,\s]+", segment)] + [False]
    words = t.parse(text)
    t.check(len(words) == len(flags), f"separators do not fit the words: {text}")
    return [(*word, flag) for word, flag in zip(words, flags)]


def read(lines, language):
    """Pages as t806 reads them, and the (page, line, word) places followed by a doubtful space."""
    pages, doubt, keep = {}, set(), None
    for line in lines:
        if m := t.HEADER.match(line):
            keep = m[1] if dict(re.findall(r"\$(\w)=(\w)", m[2])).get("L") == language else None
        elif (m := t.LOCUS.match(line)) and m[1] == keep:
            if words := parse(m[2]):
                rows = pages.setdefault(keep, [])
                p, n = list(pages).index(keep), len(rows)
                doubt.update((p, n, k) for k, (_, _, flag) in enumerate(words) if flag)
                rows.append(([(w, g) for w, g, _ in words], "<%>" in m[2]))
    return list(pages.values()), doubt


def certain(pages, doubt):
    """t806's layout, keeping the pairs with no doubtful space between their words."""
    layout = t.Layout(pages)
    for k in range(3):
        kept = [(i, j) for i, j in layout.pairs[k].T
                if not any((p, n, c + m) in doubt for p, n, c in [layout.slots[i]] for m in range(k + 1))]
        layout.pairs[k] = np.array(kept).reshape(-1, 2).T
    return layout


def joined(pages, doubt):
    """The pages with the two words at each doubtful space made one."""
    out = []
    for p, rows in enumerate(pages):
        page = []
        for n, (words, starts) in enumerate(rows):
            row = []
            for k, (w, g) in enumerate(words):
                if (p, n, k - 1) in doubt:
                    w = tuple(re.findall(r"@\d+;|c[tkpf]h|ch|sh|.", "".join(row.pop()[0] + w)))
                row.append((w, g))
            page.append((row, starts))
        out.append(page)
    return out


def split_at_doubt(pages, layout, count, rng, unmarked=0):
    """One exchange, then `count` words cut in two with a doubtful space between the pieces.

    `unmarked` of the cuts get a certain space instead.
    """
    moved = {slot: layout.tokens[s] for slot, s in zip(layout.slots, layout.shuffles(rng, 1)[0])}
    whole = [(p, n, k) for p, rows in enumerate(pages) for n, (words, _) in enumerate(rows)
             for k, (w, _) in enumerate(words) if len(moved.get((p, n, k), w)) > 1]
    cuts = {whole[i] for i in rng.choice(len(whole), count, replace=False)}
    hidden = set()
    if unmarked:
        ordered = sorted(cuts)
        hidden = {ordered[i] for i in rng.choice(len(ordered), unmarked, replace=False)}
    out, doubt = [], set()
    for p, rows in enumerate(pages):
        page = []
        for n, (words, starts) in enumerate(rows):
            row = []
            for k, (w, g) in enumerate(words):
                w = moved.get((p, n, k), w)
                if (p, n, k) in cuts:
                    cut = rng.integers(1, len(w))
                    if (p, n, k) not in hidden:
                        doubt.add((p, n, len(row)))
                    row += [(w[:cut], g), (w[cut:], g)]
                else:
                    row.append((w, g))
            page.append((row, starts))
        out.append(page)
    return out, doubt


class Arm(t.Arm):
    """t806's arm, with the matching plant shared across certain spaces only."""

    def __init__(self, layout, shuffles, doubt):
        super().__init__(layout, shuffles)
        self.after = np.array([slot in doubt for slot in layout.slots])

    def plant(self, kind, weight, rng):
        if kind != "match":
            return super().plant(kind, weight, rng)
        layout = self.layout
        x = layout.length[layout.shuffles(rng, 1)[0]]
        left, other = rng.standard_normal((2, layout.words + 2))
        right = np.where(self.after, other[layout.index], left[layout.index + 1])
        shared = (left[layout.index] + right) / np.sqrt(2)
        noise = rng.standard_normal(len(x))
        return t.assign(layout, x, np.sqrt(weight) * shared + np.sqrt(1 - weight) * noise)


def called(got):
    return t.d_call(got) and got["E1"] >= FLOOR


def stream(*parts):
    return np.random.default_rng(Random(" ".join(map(str, (SEED, *parts)))).getrandbits(64))


def lines_of(ivtff, name):
    return (ivtff / t.FILES[name]).read_bytes().decode("latin-1").splitlines()


def summary(got):
    mean = {k: float(np.mean([g[k] for g in got])) for k in ("E1", "E2", "E3", "D")}
    return {"called": sum(map(called, got)), "mean": mean}


def gate(ivtff, out):
    pages, doubt = read(lines_of(ivtff, "ZL"), "B")
    layout = certain(pages, doubt)
    arm = Arm(layout, layout.shuffles(stream("null"), t.DRAWS), doubt)
    whole = t.Layout(pages)
    result = {"runs": RUNS, "match_target": MATCH, "doubtful_spaces": len(doubt), "words": layout.words,
              "eligible": len(layout.cell), "pairs": [len(i) for i, _ in layout.pairs],
              "all_pairs": [len(i) for i, _ in whole.pairs], "arms": {}}

    weight = arm.weight("match", MATCH, Random(f"{SEED} match pilot").getrandbits(64))
    for label, kind, w in (("match", "match", weight), ("nothing", "nothing", 0)):
        rng = stream(label)
        result["arms"][label] = {"weight": w, **summary(
            [t.test(layout, arm.plant(kind, w, rng), arm.shuffles) for _ in range(RUNS)])}

    rng, dropped, kept = stream("split"), [], []
    for _ in range(RUNS):
        cut_pages, cut_doubt = split_at_doubt(pages, whole, len(doubt), rng)
        cut = certain(cut_pages, cut_doubt)
        shuffles = cut.shuffles(rng, t.DRAWS)
        dropped.append(t.test(cut, cut.length, shuffles))
        every = t.Layout(cut_pages)
        kept.append(t.test(every, every.length, shuffles))
    result["arms"]["split"] = summary(dropped)
    result["arms"]["split, doubtful pairs kept"] = summary(kept)

    rng, hidden = stream("split unmarked"), []
    for _ in range(RUNS):
        cut_pages, cut_doubt = split_at_doubt(pages, whole, len(doubt), rng, len(doubt) // 4)
        cut = certain(cut_pages, cut_doubt)
        hidden.append(t.test(cut, cut.length, cut.shuffles(rng, t.DRAWS)))
    # beside, with no bar
    result["arms"]["split, a quarter unmarked"] = {**summary(hidden), "d_calls": sum(map(t.d_call, hidden))}

    calls = {k: v["called"] for k, v in result["arms"].items()}
    result["pass"] = calls["match"] >= 160 and calls["split"] <= 20 and calls["nothing"] <= 20
    print(json.dumps(result, indent=1))
    t.save(out, "gate", result)


def score(ivtff, out):
    path = out / "gate.json"
    t.check(path.exists() and json.loads(path.read_text())["pass"], "the gate has not passed")
    pages, doubt = read(lines_of(ivtff, "ZL"), "B")
    result = {}
    for label, layout in (("certain spaces", certain(pages, doubt)),
                          ("doubtful spaces joined", t.Layout(joined(pages, doubt))),
                          ("IT2a, all pairs", t.Layout(t.read(lines_of(ivtff, "IT"), "B")))):
        got = t.test(layout, layout.length, layout.shuffles(stream("null", label), t.DRAWS))
        result[label] = {"eligible": len(layout.cell), "pairs": [len(i) for i, _ in layout.pairs], **got,
                         "called": called(got)}
    main = result["certain spaces"]
    result["verdict"] = ("supported" if main["called"] else
                         "refuted" if main["pD"] > t.ALPHA or main["E1"] < FLOOR else "undecided")
    print(json.dumps(result, indent=1))
    t.save(out, "score", result)


def fixture(ivtff, out):
    got = [(len(w), g, flag) for w, g, flag in parse("<%>ol,or.al<->ar,dy.{c'y},<!x>[a:o]l<$>")]
    t.check(got == [(2, 0, True), (2, 0, False), (2, 0, False), (2, 1, True), (2, 1, False), (2, 1, True),
                    (2, 1, False)], f"parse {got}")

    text = ["<f1r>  <! $L=B>", "<f1r.1,@P0>  <%>aa.bb.cc.dd,ee.ff.gg.hh.ii.jj<$>"]
    pages, doubt = read(text, "B")
    layout = certain(pages, doubt)
    pairs = [{(int(layout.pos[i]), int(layout.pos[j])) for i, j in zip(*p)} for p in layout.pairs]
    t.check(pairs[0] == {(2, 3), (4, 5), (5, 6), (6, 7), (7, 8)}, f"one apart {pairs[0]}")
    t.check(pairs[1] == {(4, 6), (5, 7), (6, 8)}, f"two apart {pairs[1]}")
    t.check(pairs[2] == {(4, 7), (5, 8)}, f"three apart {pairs[2]}")

    pages, doubt = read(["<f1r>  <! $L=B>", "<f1r.1,@P0>  c,th.o,l,y.?,a"], "B")
    got = [w for w, _ in joined(pages, doubt)[0][0][0]]
    t.check(got == [("cth",), ("o", "l", "y"), ("?", "a")], f"joined {got}")

    pages, _ = read(t.made_up(Random(SEED), 40, 20, False), "B")
    whole = t.Layout(pages)
    cut_pages, cut_doubt = split_at_doubt(pages, whole, 300, stream("fixture"))
    words = sum(len(w) for page in cut_pages for w, _ in page)
    t.check(len(cut_doubt) == 300 and words == whole.words + 300, "wrong number of cuts")
    lengths = lambda ps: sum(len(u) for page in ps for w, _ in page for u, _ in w)
    t.check(lengths(cut_pages) == lengths(pages), "a cut lost glyphs")
    t.check(len(split_at_doubt(pages, whole, 300, stream("fixture"), 75)[1]) == 225, "wrong number marked")

    rng = Random(SEED)
    doubt = {(p, n, k) for p in range(40) for n in range(20) for k in range(9) if rng.random() < .3}
    layout = certain(pages, doubt)
    arm = Arm(layout, layout.shuffles(stream("fixture null"), t.DRAWS), doubt)
    x = arm.plant("match", .9, stream("fixture plant"))
    on, off = t.test(layout, x, arm.shuffles), t.Layout(pages)
    off.pairs[0] = np.array([(i, j) for i, j in zip(*off.pairs[0]) if off.slots[i] in doubt]).T
    across = t.test(off, x, arm.shuffles)
    t.check(on["E1"] > .3 and abs(across["E1"]) < .1, f"plant: {on['E1']} certain, {across['E1']} doubtful")
    result = {"certain": on["E1"], "doubtful": across["E1"]}
    t.save(out, "fixture", result)
    print("fixture pass", result)


def main():
    t.check(len(sys.argv) == 4 and sys.argv[3] in ("fixture", "gate", "score"), __doc__)
    ivtff, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    {"fixture": fixture, "gate": gate, "score": score}[sys.argv[3]](ivtff, out)


if __name__ == "__main__":
    main()
