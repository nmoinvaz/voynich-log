"""T1821 gate dry run, degraded keys. Plan: results/t1821/degrade/plan.md. The T580 tune cipher only.

Usage: t1821_degrade.py LATIN_XML OUTDIR controls|run [NAME=STATE_REPORT...]
"""
import collections
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1821_score as S  # noqa: E402

TUNE = Path(__file__).resolve().parent.parent / "results" / "t587" / "t580_B_units.jsonl"
NWORDS = 23000
LEVELS, SEEDS = (50, 60, 70, 80, 90), (1, 2, 3)


def units():
    """The tune cipher's units in text order, each ((role, glyphs), true letter)."""
    words = [w for line in TUNE.read_text().splitlines() for w in json.loads(line)][:NWORDS]
    return [((u[0], u[1]), u[2]) for w in words for u in w]


def true_key(us):
    seen = collections.defaultdict(collections.Counter)
    for u, c in us:
        seen[u][c] += 1
    return {u: sorted(n.items(), key=lambda x: (-x[1], x[0]))[0][0] for u, n in seen.items()}


def read(us, key):
    return "".join(key[u] for u, _ in us)


def accuracy(us, letters):
    return sum(a == c for a, (_, c) in zip(letters, us)) / len(us)


def degrade(us, key, level, seed):
    """Give units wrong letters, in a seeded order, until only `level` percent of the letters read are right."""
    rnd = random.Random(f"1821-degrade-{seed}")
    count = collections.Counter(u for u, _ in us)
    order = sorted(count)
    rnd.shuffle(order)
    freq = collections.Counter(c for _, c in us)
    wrong = {}
    for u in order:
        others = sorted(c for c in freq if c != key[u])
        wrong[u] = rnd.choices(others, weights=[freq[c] for c in others])[0]
    out, lost = dict(key), 0
    target = round((1 - level / 100) * len(us))
    right = collections.Counter(u for u, c in us if c == key[u])
    for u in order:
        gone = right[u]
        if lost + gone <= target:
            out[u] = wrong[u]
            lost += gone
    return out


def controls(us, scorer, od):
    truth = "".join(c for _, c in us)
    by_key = read(us, true_key(us))
    mine = scorer.share(truth)
    control = scorer.share(scorer.control[:len(truth)])
    mixed = list(truth)
    random.Random("1820-n1").shuffle(mixed)
    null = scorer.share("".join(mixed))
    rows = [
        dict(control="P2a true key reads the tune cipher", value=accuracy(us, by_key), bar=">= .999", passed=accuracy(us, by_key) >= .999),
        dict(control="P2b tune plaintext share against a held Latin passage", value=dict(tune=mine, passage=control),
             bar="differ by at most .05", passed=abs(mine["share"] - control["share"]) <= .05),
        dict(control="N1 letters shuffled", value=null, bar="lower than the plaintext by more than .05",
             passed=mine["share"] - null["share"] > .05),
    ]
    res = dict(passed=all(r["passed"] for r in rows), rows=rows)
    (od / "controls.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))
    return res["passed"]


def run(us, scorer, od, states):
    key = true_key(us)
    rows = []

    def row(kind, level, seed, k):
        letters = read(us, k)
        rows.append(dict(kind=kind, level=level, seed=seed, letters_right=accuracy(us, letters),
                         units_right=sum(k[u] == key[u] for u in key) / len(key), unit_types=len(key), **scorer.share(letters)))
        print(json.dumps(rows[-1]), flush=True)

    row("true key", 100, None, key)
    for level in LEVELS:
        for seed in SEEDS:
            row("degraded", level, seed, degrade(us, key, level, seed))
    for arg in states:
        name, path = arg.split("=", 1)
        rows.append(dict(kind="blind reading", name=name, **scorer.share(S.letters_of(path))))
        print(json.dumps(rows[-1]), flush=True)
    (od / "degrade.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))


if __name__ == "__main__":
    scorer = S.Scorer(Path(sys.argv[1]).parent, Path(sys.argv[1]).parent.parent)
    od = Path(sys.argv[2])
    od.mkdir(parents=True, exist_ok=True)
    if sys.argv[3] == "controls":
        sys.exit(0 if controls(units(), scorer, od) else 3)
    assert json.loads((od / "controls.json").read_text())["passed"], "the controls have not passed"
    run(units(), scorer, od, sys.argv[4:])
