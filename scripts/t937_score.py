"""Compare recorded endpoints with exact uniform rotations of each locus."""
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t937_gate import PILOT, collect, cutoff, distribution, ends, gate, margins, require, rotations, save


def verdict(zl, it):
    if zl and it:
        return "supported"
    return "undecided" if zl or it else "refuted"


def score():
    gate(verify=True)
    data = {name: collect(name, blind=False)[0] for name in PILOT}
    shared = set.intersection(*(set(d) for d in data.values()))
    require(shared, "no shared loci")
    results, loci, pages, tails, hits = [], [], [], [], []
    for name, kept in data.items():
        require(sha256(repr(margins(kept)).encode()).hexdigest() == PILOT[name][-1], "ordered margins")
        by_page = defaultdict(list)
        for key, s in sorted(kept.items()):
            first, last = ends(s)
            k = sum(v <= 2 for v in s)
            loci.append((name, *key, int(key in shared), len(s), k, s[0], s[-1], first, last))
            by_page[key[0]].append((first, last, Fraction(k, len(s))))
        for p, rows in sorted(by_page.items()):
            a, b, mu = map(sum, zip(*rows))
            pages.append((name, p, len(rows), a, b, f"{float(mu):.8f}"))
        for subset, keys in (("all", set(kept)), ("shared", shared)):
            sample = {key: kept[key] for key in sorted(keys)}
            rows = margins(sample)
            w = rotations(rows)
            total = sum(w)
            expected = sum(Fraction(k, m+1) for _, _, m, k in rows)
            require(expected == Fraction(sum(j*v for j, v in enumerate(w)), total), "rotation mean")
            for slot, pos in (("last", 1), ("first", 0)):
                x = sum(ends(s)[pos] for s in sample.values())
                num = sum(w[x:])
                require(w[x] > 0 and (20*num <= total) == (x >= cutoff(distribution(rows))), "tail")
                primary = subset == "all" and slot == "last"
                if primary:
                    hits.append(20*num <= total)
                results.append((name, subset, slot, len({p for p, _ in keys}), len(keys), x,
                                f"{float(expected):.8f}", f"{float(x/expected):.6f}",
                                f"{num/total:.10f}", int(hits[-1]) if primary else ""))
                tails.append((name, subset, slot, num, total))
    save("loci", "reading page locus shared words short first_length last_length first_short last_short", loci)
    save("pages", "reading page loci first_short last_short expected", pages)
    save("score", "reading subset slot pages loci X expected ratio upper_p hit", results)
    save("tails", "reading subset slot at_least_X rotations", tails)
    save("call", "ZL3b IT2a decision", [(int(hits[0]), int(hits[1]), verdict(*hits))])
    print(verdict(*hits))


if __name__ == "__main__":
    score()
