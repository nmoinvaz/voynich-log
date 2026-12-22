"""Exact paragraph-conditional direction test. See results/t643/plan.md."""
from collections import Counter
from fractions import Fraction
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t636_roles as roles
import t643_exact as ex


def load(path):
    rows, hdr = roles.lines_from(path), roles.headers(path)
    out = {}
    for lang in "AB":
        d = roles.original.D(lang, rows, hdr)
        paras = []
        for i, g in enumerate(d.fg):
            if d.pos[i] == 0:
                paras.append([])
            paras[-1].append(i)
        for p in paras:
            if [i for i in p if roles.role(d, i) == "middle"] != p[2:-1]:
                raise ValueError("inconsistent paragraph roles")
        out[lang] = ["".join({"q": "q", "ch": "c"}.get(d.alpha[d.fg[i]], "o")
                             for i in p) for p in paras]
    return out


def tails(dist):
    f, d = Counter(), Counter()
    for (i, j), n in dist.items():
        f[i] += n
        d[i-j] += n
    n = sum(dist.values())
    def upper(marginal):
        return {k: Fraction(sum(v for j, v in marginal.items() if j >= k), n) for k in marginal}
    return upper(f), upper(d)


def call(key, ref):
    f, r = key
    pf, pd = ref[0][f], ref[1][f-r]
    return pf, pd, pf < Fraction(1, 100) and pd < Fraction(1, 100)


def shuffled(paras, rng):
    result = []
    for p in paras:
        if len(p) < 5:
            result.append(p)
            continue
        middle = list(p[2:-1])
        rng.shuffle(middle)
        result.append(p[:2] + "".join(middle) + p[-1])
    return result


def check(base, plant, mode, target):
    for p, q in zip(base, plant, strict=True):
        if p[:2] != q[:2] or p[-1] != q[-1] or ex.inventory(p) != ex.inventory(q):
            raise ValueError("plant changed fixed lines or inventory")
    pair = ex.totals(plant)
    if ex.count_mode(pair, mode) != target:
        raise ValueError("plant missed target")
    return pair


def row(*fields):
    print("| " + " | ".join(map(str, fields)) + " |")


def table(title, headings):
    print(f"\n## {title}\n")
    row(*headings.split())
    row(*(["---"]*len(headings.split())))


def mobility(name, lang, paras):
    moving = [p for p in paras if len(p) >= 5]
    row(name, lang, len(paras), len(moving), sum(map(len, paras)), sum(len(p)-3 for p in moving),
        sum(len(ex.distribution(p)) > 1 for p in moving))


def calibrate(name, paras):
    dist = ex.joint(paras)
    ref = tails(dist)
    mean, goal, feasible = ex.target(dist)
    rng = Random(643)
    forward = ex.conditional_tables(paras, "forward")
    neighbor = ex.conditional_tables(paras, "neighbor")
    hits = random_hits = neighbor_hits = 0
    for _ in range(20):
        base = shuffled(paras, rng)
        random_hits += call(ex.totals(base), ref)[2]
        plant = ex.condition(base, "forward", feasible, forward, rng)
        pair = check(paras, plant, "forward", feasible)
        hits += call(pair, ref)[2]
        matched = ex.condition(base, "neighbor", sum(pair), neighbor, rng)
        other = check(paras, matched, "neighbor", sum(pair))
        neighbor_hits += call(other, ref)[2]
    weights = {key: m for key, m in dist.items() if key[0] == feasible}
    exact = sum(m for key, m in weights.items() if call(key, ref)[2])/sum(weights.values())
    ok = hits >= 18 and neighbor_hits <= 1 and random_hits <= 1
    row(name, f"{mean:.3f}", goal, max(f for f, r in dist), feasible, hits, neighbor_hits,
        random_hits, f"{exact:.4%}", "pass" if ok else "fail")
    return ref if ok else None


def main(repo, mutate):
    test = tails({(2, 0): 1, (0, 1): 99 if mutate else 100})
    if not call((2, 0), test)[2] or call((0, 1), test)[2]:
        raise ValueError("exact tail check failed")
    data = {name: load(repo / "voynich_20261028/data" / f"{name}-n.txt") for name in ("ZL3b", "IT2a")}
    print("# T643 · Within-paragraph direction")
    table("Mobility", "Reading Section Paragraphs Movable-paragraphs Lines Movable-lines Variable-paragraphs")
    for name, sections in data.items():
        for lang, paras in sections.items():
            mobility(name, lang, paras)
        mobility(name, "Pooled", sections["A"]+sections["B"])
    table("Controls out of 20", "Reading Mean-F Goal Maximum Target Ordered Neighbors Unplanted Exact-power Status")
    refs = {name: calibrate(name, sections["A"]+sections["B"]) for name, sections in data.items()}
    calls = []
    for name, ref in refs.items():
        if ref is None:
            print(f"\n{name} withheld.")
            continue
        table(name, "Section F Reverse D p-F p-D")
        parts = data[name]
        for lg, paras in parts.items():
            f, r = ex.totals(paras)
            row(lg, f, r, f-r, "-", "-")
        f, r = ex.totals(parts["A"]+parts["B"])
        pf, pd, ordered = call((f, r), ref)
        row("Pooled", f, r, f-r, f"{float(pf):.8g}", f"{float(pd):.8g}")
        calls.append((pf, pd, ordered))
    if len(calls) != 2:
        print("\nNo joint verdict.")
        raise SystemExit("Calibration failed")
    if all(hit for _, _, hit in calls):
        print("\nOrdered.")
    elif all(pf < Fraction(1, 100) and pd > Fraction(1, 20) for pf, pd, _ in calls):
        print("\nNeighbors without order.")
    elif all(pf > Fraction(1, 20) for pf, _, _ in calls):
        print("\nClustering only.")
    else:
        print("\nMixed.")


if __name__ == "__main__":
    ex.demo() if "--demo" in sys.argv else main(Path(sys.argv[1]), "--mutate=tail" in sys.argv)
