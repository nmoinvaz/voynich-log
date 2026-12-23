"""Effect of each unstated parse step: undo it alone from the reviewed parse. Also count the close pairs the 100% plant leaves.
Usage: t1308_unstated.py OUT.csv PLANT.csv"""
import csv
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1308_recount as R  # noqa: E402
import t1308_reviewed as V  # noqa: E402


def parse(drop_unclear=True, star=False, join=True, end=False):
    lang, paras, cur = {}, {"A": [], "B": []}, {}
    closed = set()
    with open(R.ZL, encoding="utf-8") as fh:
        for raw in fh:
            h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
            if h:
                lang[h[1]] = h[2]
                continue
            m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
            if not m or m[1] not in lang:
                continue
            t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
            if not join:
                t = t.replace("<~>", ".")
            start = "<%>" in t or m[3] == "@" or (star and m[3] == "*")
            stop = "<$>" in t
            t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
            words = [w for w in t.split(".") if w and (not drop_unclear or re.fullmatch(r"[a-z]+", w))]
            if not words:
                continue
            lg = lang[m[1]]
            if start or lg not in cur or cur[lg][0][0] != m[1] or (end and lg in closed):
                cur[lg] = []
                paras[lg].append(cur[lg])
            closed.discard(lg)
            if stop:
                closed.add(lg)
            cur[lg].append((m[1], lg, tuple(R.GLYPH.findall(words[0]))))
    return paras["A"] + paras["B"]


def count(paras, chars=False):
    if chars:
        paras = [[(p, lg, tuple("".join(o))) for p, lg, o in para] for para in paras]
    t = R.Text(paras)
    d = [R.dist(t.ops[a], t.ops[b]) for a, b in t.pairs if t.ops[a][0] == t.ops[b][0]]
    return len(t.pairs), len(d), f"{sum(d) / len(d):.4f}", d.count(0)


def main():
    rows = [("reviewed convention", count(parse())),
            ("keep words with ? or @nnn; as openings", count(parse(drop_unclear=False))),
            ("locus position * also starts a paragraph", count(parse(star=True))),
            ("<$> also ends a paragraph", count(parse(end=True))),
            ("<~> breaks a word", count(parse(join=False))),
            ("EVA characters as glyphs", count(parse(), chars=True))]
    with open(sys.argv[1], "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["step", "pairs", "same_first_glyph", "D_mean", "identical"])
        for name, v in rows:
            w.writerow([name, *v])
    text = R.Text(V.parse())

    def close(ops):
        return sum(ops[a][0] == ops[b][0] and R.dist(ops[a], ops[b]) <= 2 for a, b in text.pairs)

    with open(sys.argv[2], "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["seed", "close_before", "swaps", "close_after"])
        for seed in range(R.PLANT_SEEDS):
            ops, _, swaps = V.plant(text, 1.0, random.Random(seed))
            w.writerow([seed, close(text.ops), swaps, close(ops)])


if __name__ == "__main__":
    main()
