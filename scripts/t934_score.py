"""Count phase matches on eligible starts and apply exact upper tails."""
from fractions import Fraction
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t934_gate import PILOT, combine, count, cutoff, gate, law, margin, require, sample, save


def expectation(w):
    return Fraction(sum(x*k for x, k in w.items()), sum(w.values()))


def verdict(hits):
    return ("refuted", "undecided", "supported")[hits]


def score():
    gate(verify=True)
    require([verdict(i) for i in range(3)] == ["refuted", "undecided", "supported"], "verdict")
    pages, results, tails = [], [], []
    hits = 0
    for name in PILOT:
        groups = {"all": [], "Q20": [], "other": []}
        for page, q, seq in sample(name):
            x = count(seq)
            # Allocate one line number per parsed P line to check each start directly.
            index = [i for i, length in enumerate(seq, 1) for _ in range(length)]
            starts = [index.index(j)+1 for j in range(3, len(seq))]
            require(x == sum(i % 2 for i in starts), page + " line numbering")
            w = law(*margin(seq))
            require(x in w, page + " null support")
            pages.append((name, page, q, len(seq), len(starts), x, f"{float(expectation(w)):.6f}"))
            for group in ("all", "Q20" if q == "T" else "other"):
                groups[group].append((len(starts), x, w))
        for group, rows in groups.items():
            n = sum(r[0] for r in rows)
            obs = sum(r[1] for r in rows)
            w = combine(r[2] for r in rows)
            mu = expectation(w)
            require(mu == sum(expectation(r[2]) for r in rows), "mean")
            total = sum(w.values())
            tail = sum(v for x, v in w.items() if x >= obs)
            hit = 20*tail <= total
            require(hit == (obs >= cutoff(w)), "critical value")
            if group == "all":
                hits += hit
            results.append((name, group, len(rows), sum(len(r[2]) > 1 for r in rows), n, obs,
                            f"{float(mu):.6f}", f"{obs/n:.6f}", f"{float(mu/n):.6f}",
                            f"{tail/total:.10f}", int(hit) if group == "all" else ""))
            tails.append((name, group, tail, total))
    save("pages", "reading page quire paragraphs starts X expected", pages)
    save("score", "reading group pages variable starts X expected share null_share upper_p hit", results)
    save("tails", "reading group at_least_X total", tails)
    save("call", "hits decision", [(hits, verdict(hits))])
    print(verdict(hits))


if __name__ == "__main__":
    score()
