"""T622. Page clustering among high-scoring one-offs outside paragraph openings."""
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nulls_hapax_confirm import lines_from
from nulls_hapax_explore import T, token_sides


class Result(NamedTuple):
    eligible: int
    selected: int
    excess: float
    p: float

    @property
    def flag(self):
        return self.excess > 0 and self.p < .01


def background(paras, seed):
    rng = random.Random(seed)
    pool = defaultdict(list)
    for par in paras:
        pool[par["sec"]].extend(par["lines"][1:])
    for lines in pool.values():
        rng.shuffle(lines)
    return [dict(p, lines=p["lines"][:1] + [pool[p["sec"]].pop() for _ in p["lines"][1:]])
            for p in paras]


def plant(paras, rate, concentrate, seed):
    rng = random.Random(seed + 100)
    out = [dict(p, lines=[line.copy() for line in p["lines"]]) for p in paras]
    used = {w for p in paras for line in p["lines"] for w in line}
    types = sorted(w for w in used if len(w) >= 2)
    body = [(i, j, len(line)) for i, p in enumerate(paras) for j, line in enumerate(p["lines"]) if j]
    pages = sorted({paras[i]["page"] for i, _, n in body if n >= 2})
    keep = set(rng.sample(pages, round(.2 * len(pages))) if concentrate else pages)
    gaps = [(i, j, k) for i, j, n in body if paras[i]["page"] in keep for k in range(1, n)]
    count = round(sum(n for _, _, n in body) * rate / (1 - rate))
    for i, j, k in sorted(rng.sample(gaps, count), reverse=True):
        while True:
            a, b = rng.choice(types), rng.choice(types)
            word = a[:len(a) // 2] + b[len(b) // 2:]
            if word not in used:
                used.add(word)
                break
        out[i]["lines"][j].insert(k, word)
    return out, count


def test(paras, seed, rare=False):
    ties = random.Random(seed + 200)
    rng = random.Random(seed + 300)
    freq = Counter(w for p in paras for line in p["lines"] for w in line)
    exposure = defaultdict(list)
    ranking = []
    body = ((p["sec"], j > 0) for p in paras for j, line in enumerate(p["lines"])
            for _ in line[1:-1])
    for (word, pg, scores), (sec, later) in zip(token_sides(paras), body, strict=True):
        if later:
            exposure[sec].append(pg)
            if (2 <= freq[word] <= 4) if rare else (freq[word] == 1):
                ranking.append((sum(scores), ties.random(), sec, pg))
    top = sorted(ranking, reverse=True)[:round(.05 * len(ranking))]
    selected = defaultdict(list)
    for _, _, sec, pg in top:
        selected[sec].append(pg)

    # Within each section subtract the exposure term per selected token.
    totals = [0.] * 1000
    pairs = 0
    for sec, pages in selected.items():
        m = len(pages)
        if m < 2:
            continue
        pairs += m * (m - 1)
        pool = exposure[sec]
        weights = {p: n / len(pool) for p, n in Counter(pool).items()}
        constant = m * (m - 1) * sum(x*x for x in weights.values())
        for i in range(len(totals)):
            counts = Counter(rng.sample(pool, m) if i else pages)
            totals[i] += constant + sum(c * (c - 1 - 2 * (m - 1) * weights[p])
                                        for p, c in sorted(counts.items()))
    p = (1 + sum(x >= totals[0] for x in totals[1:])) / len(totals)
    return Result(len(ranking), len(top), 1000 * totals[0] / pairs, p)


def controls(texts):
    print("reading\tseed\trate\tarm\tinserted\teligible\ttop\texcess\tp\tflag", flush=True)
    hits = Counter()
    for name, paras in texts.items():
        for seed in range(62200, 62220):
            base = background(paras, seed)
            for rate in (.03, .01):
                for arm in ("even", "cluster"):
                    planted, count = plant(base, rate, arm == "cluster", seed)
                    r = test(planted, seed)
                    hits[name, rate, arm] += r.flag
                    print(name, seed, rate, arm, count, r.eligible, r.selected, f"{r.excess:.6f}",
                          f"{r.p:.3f}", int(r.flag), sep="\t", flush=True)
    return hits


def passed(hits, names):
    return all(hits[name, .03, "cluster"] >= 16 and hits[name, .03, "even"] <= 2 for name in names)


def main():
    repo = Path(sys.argv[1]).resolve()
    T.mx.setup(str(repo), sys.argv[4])
    hdr = T.headers(repo)
    texts = {"ZL": T.build(T.zl_lines(repo), "B", hdr),
             "IT2a": T.build(lines_from(repo / "voynich_20261028/data/IT2a-n.txt"), "B", hdr)}
    hits = controls(texts)
    print(hits, file=sys.stderr)
    if "--mutate=swap-arms" in sys.argv:
        for name in texts:
            a, b = (name, .03, "cluster"), (name, .03, "even")
            hits[a], hits[b] = hits[b], hits[a]
    if not passed(hits, texts):
        raise SystemExit("Control failed. No manuscript results.")
    print("reading\tclass\teligible\ttop\texcess\tp\tflag", file=sys.stderr)
    for name, paras in texts.items():
        for rare in (False, True):
            r = test(paras, 622, rare)
            if not rare and r.eligible != {"ZL": 1261, "IT2a": 1290}[name]:
                raise SystemExit("T385cx count mismatch")
            print(name, "rare" if rare else "one-off", *r, r.flag, sep="\t", file=sys.stderr)


if __name__ == "__main__":
    main()
