"""Measure joint long runs after verifying the committed margins and controls."""
from collections import Counter
from fractions import Fraction
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t943_gate import cutoff, distribution, gate, lines, require, save, select, variable


def check_pair(words):
    # Find the longest distance first, using the characters in each parsed token.
    strings = ["".join(w) for w, _ in words]
    eligible = {}
    for j in range(1, len(words)-1):
        word = strings[j]
        if not re.fullmatch("[a-z]+", word):
            continue
        runs = re.findall("e+|i+", word)
        if len(runs) == 1:
            eligible[j] = (runs[0][0], len(runs[0]) > 1)
    for step in range(len(words)-3, 1, -1):
        for e in eligible:
            if eligible[e][0] != "e":
                continue
            for i in (e-step, e+step):
                if i in eligible and eligible[i][0] == "i" and words[e][1] == words[i][1]:
                    return e, i, eligible[e][1], eligible[i][1]
    return None


def score():
    samples = gate(verify=True)
    report, detail, tails, hits = [], [], [], []
    for name, rows in samples.items():
        joint, counts = Counter(), Counter()
        for page, number, words in lines(name):
            pair = select(words)
            positions = None
            if pair:
                e, i = pair
                positions = (e[0], i[0], e[3], i[3])
                key = (page, i[2])
                counts[key, e[3], i[3]] += 1
                joint[key] += e[3] and i[3]
            require(positions == check_pair(words), f"selection {name} line {number}")
        movable = []
        offset = 0
        require(set(joint) == {r[0] for r in rows}, "group inventory")
        for j, (key, a, b, k) in enumerate(rows, 1):
            x = joint[key]
            cells = [counts[key, u, v] for u in (True, False) for v in (True, False)]
            require(cells == [x, a-x, k-x, b-k+x], "group margins")
            varies = variable(a, b, k)
            if varies:
                movable.append((key, a, b, k))
            else:
                offset += x
            detail.append((name, j, key[0], int(varies), *cells))
        for arm, selected in (("all", rows), ("variable", movable)):
            obs = sum(joint[key] for key, *_ in selected)
            mu = sum(Fraction(a*k, a+b) for _, a, b, k in selected)
            w = distribution(selected)
            den, num = sum(w), sum(w[obs:])
            require(w[obs] and sum(i*v for i, v in enumerate(w)) == mu*den, "support or mean")
            hit = 20*num <= den
            require(hit == (obs >= cutoff(w)), "inclusive tail")
            if arm == "all":
                hits.append(hit)
                pooled = obs, mu, Fraction(num, den)
            else:
                require((obs+offset, mu+offset, Fraction(num, den)) == pooled, "fixed groups")
            report.append((name, arm, len({key[0] for key, *_ in selected}), len(selected),
                           sum(a+b for _, a, b, k in selected), obs, f"{float(mu):.6f}", cutoff(w),
                           f"{num/den:.10f}", int(hit) if arm == "all" else ""))
            tails.append((name, arm, num, den))
    decision = ("refuted", "undecided", "supported")[sum(hits)]
    save("groups", "reading group page variable both_long E_only I_only neither", detail)
    save("score", "reading subset pages groups lines X expected cut upper_p hit", report)
    save("tails", "reading subset at_least_X total", tails)
    save("call", "ZL IT decision", [(int(hits[0]), int(hits[1]), decision)])
    for row in report:
        print(*row)
    print(decision)


if __name__ == "__main__":
    score()
