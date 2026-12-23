"""T1590: size of each other reading of a step T628's plan leaves unstated. Decides nothing.
Usage: python3.14 -I -B t1590_effects.py OUTFILE"""
import json, random, statistics, sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1590_count as C  # noqa: E402

med = statistics.median


def samples(pages, rnd, in_place):
    order = list(range(len(pages)))
    for _ in range(C.DRAWS):
        if not in_place:
            order = list(range(len(pages)))
        rnd.shuffle(order)
        words = []
        for i in order:
            words += pages[i]
            if len(words) >= C.SIZE:
                break
        yield words


def variant(counts_from_model=False, shared_random=False, in_place=False):
    one = random.Random(628)
    res = {}
    for L in "AB":
        base = C.model(L)
        row = {}
        for name, pages in (("model", base), ("planted", C.planted(base, L)), ("flat", C.flat(base, L))):
            section = Counter(w for p in (base if counts_from_model else pages) for w in p)
            total = sum(section.values())
            rnd = one if shared_random else random.Random(628)
            draws = [C.measure(ws, section, total) for ws in samples(pages, rnd, in_place)]
            row[name] = med(C.share(draws))
        row["planted_ratio"] = row["planted"] / row["model"]
        row["flat_rel"] = row["flat"] / row["model"] - 1
        res[L] = row
    res["gate_planted"] = all(res[L]["planted_ratio"] >= 1.5 for L in "AB")
    res["gate_shuffled"] = all(abs(res[L]["flat_rel"]) <= .10 for L in "AB")
    return res


if __name__ == "__main__":
    res = {name: variant(**kw) for name, kw in (
        ("reviewed convention", {}),
        ("controls use the model's section counts", {"counts_from_model": True}),
        ("one Random(628) shared by all six texts", {"shared_random": True}),
        ("index list reshuffled in place between draws", {"in_place": True}))}
    Path(sys.argv[1]).write_text(json.dumps(res, indent=1) + "\n")
    for name, r in res.items():
        print(f"{name}: " + "; ".join(f"{L} model {r[L]['model']:.1%} planted {r[L]['planted']:.1%} "
                                       f"ratio {r[L]['planted_ratio']:.2f} shuffled {r[L]['flat_rel']:+.1%}" for L in "AB")
              + f"; gates planted {r['gate_planted']}, shuffled {r['gate_shuffled']}")
