"""T1783 gate: pair counts, the planted and the scattered Latin Bible. Writes gate.md to stdout."""
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t1783_lib as T  # noqa: E402

PAIRS, RISE, FLOOR = 3000, .10, .05


def self_test(ns):
    units = [[[("a",)] * k] for k in (4, 4, 9, 2)]
    assert [T.size(p) for _, p in T.group(units, 8)] == [8, 9, 2]
    assert T.size([l for u in T.take([[[("a",)] * 9000], [[("b",)] * 9000]]) for l in u]) == T.NTOK
    rng = random.Random(0)
    own = [(p, [[(str(p), str(rng.randrange(5))) for _ in range(9)] for _ in range(10)]) for p in range(20)]
    assert T.share(ns, own, 1)["share"] > .9
    new = T.plant(own, random.Random(1))
    assert T.pair_count(new) == T.pair_count(own)
    for (_, a), (_, b) in zip(own, new):
        old, got = [w for l in a for w in l], [w for l in b for w in l]
        assert all(sum(x != y for x, y in zip(u, v)) <= 1 and len(u) == len(v) for u, v in zip(old, got))
        assert len({u for u, v in zip(old, got) if u != v}) == round(.2 * len(set(old)))
    dealt = T.scatter(own, random.Random(1))
    assert sorted(l for _, ls in dealt for l in ls) == sorted(l for _, ls in own for l in ls)


def main():
    ns = T.base()
    self_test(ns)
    for key in "AB": assert T.voy(ns, "ZL3b-n", key) == ns["voy"](key)
    ok = True
    print("# T1783 gate\n")
    per = {key: T.words_per_page(T.voy(ns, "IT2a-n", key)) for key in "AB"}
    print(f"IT2a words per page (counts only): A {per['A']:.2f}, B {per['B']:.2f}.\n")
    print("## Neighbor pairs, bar 3,000\n\n| control | units | words | pairs | verdict |\n|---|---:|---:|---:|---|")
    for name, f in T.CONTROLS:
        pages = T.natural(T.take(f()))
        pages = [(p, ls) for p, ls in pages if ls]
        n = T.pair_count(pages); ok &= n >= PAIRS
        print(f"| {name} | {len(pages)} | {sum(T.size(ls) for _, ls in pages)} | {n} | {'pass' if n >= PAIRS else 'FAIL'} |")
    pos, neg = [], []
    for key in "AB":
        pages = ns["lang"]("Latin", per[key])
        for seed in T.SEEDS:
            raw = T.share(ns, pages, seed)
            new = T.share(ns, T.plant(pages, random.Random(seed + 1000)), seed)
            rise = new["share"] - raw["share"]; ok &= rise >= RISE
            pos.append(f"| {key} | {seed} | {raw['share']:.4f} | {new['share']:.4f} | {rise:+.4f} | {'pass' if rise >= RISE else 'FAIL'} |")
            s = T.share(ns, T.scatter(pages, random.Random(seed + 2000)), seed)["share"]
            ok &= abs(s) <= FLOOR
            neg.append(f"| {key} | {seed} | {s:+.4f} | {'pass' if abs(s) <= FLOOR else 'FAIL'} |")
    print("\n## Positive control: page-bound spelling in the Latin Bible, bar rise >= .10\n")
    print("| pages as | seed | raw share | planted share | rise | verdict |\n|---|---:|---:|---:|---:|---|")
    print("\n".join(pos))
    print("\n## Negative control: Latin Bible lines dealt to pages at random, bar |share| <= .05\n")
    print("| pages as | seed | share | verdict |\n|---|---:|---:|---|")
    print("\n".join(neg))
    print(f"\ngate: {'pass' if ok else 'fail'}")


if __name__ == "__main__":
    main()
