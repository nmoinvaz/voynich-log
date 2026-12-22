"""Check line totals on unordered paragraph samples and synthetic orderings."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t794_paragraphs as marks
import t832_gate as prior
from t824_gate import require, table

OUT = HERE.parent / "results/t841"
NAMES = ("ZL3b", "IT2a")


def save(name, header, rows):
    data = table(header, rows)
    path = OUT / (name + ".csv")
    if "--verify" in sys.argv:
        require(data == path.read_bytes(), "replay " + name)
    else:
        path.write_bytes(data)


def select(parts, lengths, language, ordered=False):
    selected, counts = [], Counter()
    for part in parts:
        page = part[0][0]
        if page not in language:
            continue
        require(all(k[0] == page for k in part), "page break")
        if len(part) < 6:
            counts["short"] += 1
            continue
        values = [lengths[k] for k in part[1:-1]]
        if not min(values):
            counts["empty"] += 1
            continue
        if not ordered:
            values.sort()
        selected.append((language[page], page, part[0][1], part[-1][1], values))
    return selected, counts


def sample(repo, dl, name, ordered=False):
    prior.gc.shares.old.vx.setup(repo, dl)
    base = repo / "voynich_20261028/data"
    meta = prior.gc.iv.read(base / "ZL3b-n.txt")[0]
    language = {p: h["L"] for p, h in meta.items() if h.get("L") in ("A", "B")}
    path = base / (name + "-n.txt")
    raw = marks.parse(path.read_text().splitlines())
    layout = marks.Layout(raw, "explicit")
    require(all(layout.support[:2]), "explicit marks absent")
    rows = [r for r in prior.gc.iv.read(path)[1] if r["ltype"].startswith("P")]
    keys = [(r["page"], r["num"]) for r in rows]
    require([k for k in keys if k[0] in language] ==
            [k for k in raw if k[0] in language], "A/B P inventory mismatch")
    extra = set(raw) - set(keys)
    require(all(k[0] == "fRos" for k in extra) and not set(keys)-set(raw),
            "unexpected inventory difference")
    require(len(extra) == (11 if name == "ZL3b" else 0), "outside A/B")
    lengths = {k: len(prior.glyphs(r["toks"], None)) for k, r in zip(keys, rows)}
    parts, counts = select(layout.parts, lengths, language, ordered)
    require({p[0] for p in parts} == {"A", "B"}, "empty section")
    return parts, counts, sha256(path.read_bytes()).hexdigest()


def contribution(values):
    # Each unordered pair is adjacent with probability 2/n.
    n = len(values)
    return Fraction(2 * sum((2*i + 1 - n)*v for i, v in enumerate(sorted(values))), n)


def edges(parts):
    return sum(len(row[-1]) - 1 for row in parts)


def expectation(parts):
    return sum(contribution(row[-1]) for row in parts) / edges(parts)


def total(values):
    return np.abs(np.diff(values, axis=-1)).sum(axis=-1)


def observed(parts):
    return sum(int(total(row[-1])) for row in parts)


def rng(index, arm, trial, purpose):
    return np.random.default_rng(np.random.SeedSequence([841, index, arm, trial, purpose]))


def synthetic(parts, rho, random):
    answer = []
    for section, page, first, last, values in parts:
        require(values == sorted(values), "gate saw ordered input")
        scores = random.standard_normal(len(values))
        for i in range(1, len(values)):
            scores[i] = rho*scores[i-1] + np.sqrt(1-rho*rho)*scores[i]
        perm = np.argsort(np.argsort(scores))
        answer.append((section, page, first, last, np.array(values)[perm].tolist()))
    return answer


def exchanges(parts, draws, random):
    by_size = defaultdict(list)
    for section, _, _, _, values in parts:
        by_size[section, len(values)].append(sorted(values))
    sums = {s: np.zeros(draws, dtype=np.int64) for s in "AB"}
    for (section, n), block in sorted(by_size.items()):
        for offset in range(0, draws, 500):
            target = sums[section][offset:offset+500]
            rows = np.broadcast_to(np.array(block), (len(target), len(block), n))
            target += total(random.permuted(rows, axis=-1)).sum(axis=1)
    sums["pooled"] = sums["A"] + sums["B"]
    return sums


def lower(draws, value):
    return (1 + int(np.count_nonzero(draws <= value))) / (1 + len(draws))


def fixture():
    raw = {}
    for page, size in (("f1r", 18), ("f2v", 6)):
        for i in range(1, size+1):
            raw[page, i] = (i == 7, i == 12, i == 4)
    layout = marks.Layout(raw, "explicit")
    lengths = dict.fromkeys(raw, 3)
    lengths["f1r", 15] = 0
    parts, counts = select(layout.parts, lengths, {"f1r":"A", "f2v":"B"})
    require([(p[1], p[2], p[3]) for p in parts] ==
            [("f1r", 1, 6), ("f1r", 7, 12), ("f2v", 1, 6)] and
            counts == {"empty":1}, "paragraph selection")
    a, b = (1, 1, 4, 8), (13, 14, 14, 16)
    sums = []
    for u, v in product(permutations(a), permutations(b)):
        pair = [("A", "f1r", 1, 6, u), ("B", "f2v", 1, 6, v)]
        s = observed(pair)
        if "--mutate=bridge" in sys.argv:
            s += abs(u[-1] - v[0])
        require(s == int(total(u[::-1]) + total(v[::-1])), "toy reversal or bridge")
        sums.append(s)
    exact = expectation(pair)
    require(Fraction(sum(sums), len(sums)*edges(pair)) == exact, "toy expectation")
    require(lower(np.array([1, 2, 2, 3]), 2) == .8, "ties or correction")
    draws = exchanges(pair, 999, rng(2, 0, 0, 1))
    require(set(draws["pooled"]) == set(sums), "toy permutation support")
    save("toy", "sum assignments exact_mean_per_edge",
         [[s, n, str(exact)] for s, n in sorted(Counter(sums).items())])


def gate(repo, dl):
    fixture()
    trials, summary, inventory = [], [], []
    for index, name in enumerate(NAMES):
        parts, counts, digest = sample(repo, dl, name)
        for s, page, first, last, values in parts:
            inventory.append([name, s, page, first, last, " ".join(map(str, values))])
        calls = [0, 0]
        for arm, rho in enumerate((0, .35)):
            for trial in range(1, 101):
                fake = synthetic(parts, rho, rng(index, arm, trial, 0))
                value = observed(fake)
                null = exchanges(parts, 999, rng(index, arm, trial, 1))["pooled"]
                p = lower(null, value)
                calls[arm] += int(p <= .05)
                trials.append([name, rho, trial, value, f"{p:.3f}", int(p <= .05)])
        status = "pass" if calls[0] <= 10 and calls[1] >= 80 else "untestable"
        summary.append([name, counts["short"], counts["empty"], len(parts),
                        edges(parts), *calls, status, digest])
        print(summary[-1][:-1], flush=True)
    save("inventory", "reading section page first last sorted_interiors", inventory)
    save("trials", "reading rho trial sum p called", trials)
    save("gate", "reading short empty paragraphs edges negatives plants status sha256", summary)
    require(all(row[-2] == "pass" for row in summary), "untestable")


if __name__ == "__main__":
    gate(Path(sys.argv[1]), Path(sys.argv[4]))
