"""T1085: the gate under the reviewed code's conventions (sampled null, Random(752), its plant stream).
Usage: t1085_review.py DL TABLES OUT [--readings FG2a,CD2a]. Parse from t1085_recount with REVIEWED toggles."""
import json
import os
import sys
from bisect import bisect_left
from random import Random

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1085_recount as R

CODE = {"y": "y", "o": "o", "d": "d", "q": "q", "s": "s", "ch": "C", "sh": "H"}
SEVEN_STR = {"yo", "yd", "oq", "dq", "sq", "qC", "qH"}
SEED, DRAWS, TRIALS, LEVEL, RATIO, LIMIT = 752, 10000, 20, 0.05, 1.37, 400000


def texts_of(paras):
    return ["".join(CODE.get(c, "X") for c in cls) for _, cls in paras]


def total_of(texts):
    return sum(p[i:i + 2] in SEVEN_STR for p in texts for i in range(len(p) - 1))


def draw(texts, rng):
    out = []
    for p in texts:
        if len(p) < 5:
            out.append(p)
            continue
        mid = list(p[2:-1])
        rng.shuffle(mid)
        out.append(p[:2] + "".join(mid) + p[-1])
    return out


def tail(null, x):
    ge = len(null) - bisect_left(null, x)
    return (1 + ge) / (1 + len(null))


def plant(base, goal, rng):
    text = [list(p) for p in base]
    free = [k for k, p in enumerate(text) if len(p) >= 5]
    cur = total_of(base)

    def local(p, i, j):
        return sum("".join(p[e:e + 2]) in SEVEN_STR for e in {i - 1, i, j - 1, j})

    for _ in range(LIMIT):
        if cur == goal:
            break
        k = rng.choice(free)
        p = text[k]
        i, j = rng.randrange(2, len(p) - 1), rng.randrange(2, len(p) - 1)
        if p[i] == p[j]:
            continue
        before = local(p, i, j)
        p[i], p[j] = p[j], p[i]
        d = local(p, i, j) - before
        need = goal - cur
        if need * d > 0 and abs(d) <= abs(need):
            cur += d
        else:
            p[i], p[j] = p[j], p[i]
    return ["".join(p) for p in text], cur == goal


def intact(base, text):
    return all(p[:2] == q[:2] and p[-1:] == q[-1:] and sorted(p[2:-1]) == sorted(q[2:-1]) for p, q in zip(base, text))


def binomial(n, p, rng):
    return sum(rng.random() < p for _ in range(n))


def run(paras, e):
    texts = texts_of(paras)
    n = sum(len(p) - 1 for p in texts)
    rng = Random(SEED)
    null = sorted(total_of(draw(texts, rng)) for _ in range(DRAWS))
    mean = sum(null) / len(null)
    sd = (sum((x - mean) ** 2 for x in null) / len(null)) ** 0.5
    cut = next((x for x in range(n + 2) if tail(null, x) < LEVEL), None)
    pb = min(1.0, RATIO * e / n)
    det = done = false = 0
    plants = []
    ok_all = True
    for _ in range(TRIALS):
        fresh = draw(texts, rng)
        false += cut is not None and total_of(fresh) >= cut
        goal = binomial(n, pb, rng)
        text, ok = plant(fresh, goal, rng)
        ok_all &= intact(fresh, text)
        done += ok
        hit = bool(ok and cut is not None and total_of(text) >= cut)
        det += hit
        plants.append(dict(goal=goal, planted=total_of(text), completed=bool(ok), detected=hit))
    return dict(pairs=n, paragraphs=len(texts), pages=len({pg for pg, _ in paras}), null_mean=mean, null_sd=sd, cut=cut,
                mean_goal=sum(p["goal"] for p in plants) / TRIALS, completed=done, detected=det, false=false,
                testable=det >= 16, intact=ok_all, trials=plants)


def main():
    R.low_priority()
    dl, tables, out = sys.argv[1:4]
    readings = sys.argv[5].split(",") if len(sys.argv) > 5 and sys.argv[4] == "--readings" else ["FG2a", "CD2a"]
    o = R.opts(**R.REVIEWED)
    res = {}
    for rd in readings:
        lines, paras = R.pipeline(dl, tables, rd, o)
        e = sum(float(R.expectation(c)) for _, c in paras if len(c) >= 2)
        r = run(paras, e)
        r["E"] = e
        res[rd] = r
        print(rd, {k: v for k, v in r.items() if k != "trials"}, file=sys.stderr, flush=True)
    with open(out, "w", newline="\n") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")


if __name__ == "__main__":
    main()
