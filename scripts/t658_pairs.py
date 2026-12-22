"""Exact tests of the preregistered opening pairs. See results/t658/plan.md."""
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t637_openings as gc
from t414_bh import bh
from t658_screen import PAIRS, NAME, ROOT, fixture, listing, load, means, pos
from t644_position import ex, row, study, table

PRIOR = {("o", "q"), ("q", "C"), ("q", "H"), ("d", "q")}
LEVEL = Fraction(1, 20)


def label(pair):
    return "→".join(NAME[g] for g in pair)


def mapped(p, pair):
    a, b = pair
    return "".join("q" if g == a else "c" if g == b else "o" for g in p)


def count(paras):
    return Counter(edge for p in paras for edge in zip(p, p[1:]))


def tails(mass):
    n = sum(mass.values())
    result = {}
    cumulative = 0
    for k, m in sorted(mass.items()):
        up = Fraction(n-cumulative, n)
        cumulative += m
        low = Fraction(cumulative, n)
        result[k] = (up, low, min(1, 2*min(up, low)))
    return result


def distribution(paras, pair):
    # A paragraph lacking either member contributes zero in every order.
    a, b = pair
    strings = [mapped(p, pair) for p in paras if a in p and b in p]
    return ex.conditional_tables(strings, "forward")[0]


def profile(paras, pairs, expected):
    ref = {}
    for pair in pairs:
        mass = distribution(paras, pair)
        mean = Fraction(sum(k*n for k, n in mass.items()), sum(mass.values()))
        if mean != expected[pair]:
            raise ValueError(f"exact and slot means differ for {label(pair)}")
        ref[pair] = tails(mass)
    return ref


def tests(obs, ref):
    pairs = list(ref)
    pvals = [ref[k][obs[k]][2] for k in pairs]
    hits, adjusted = bh(pvals, LEVEL)
    return {pairs[i] for i in hits}, dict(zip(pairs, adjusted))


def displaced(obs, means, hits, raw):
    hidden = {}
    for a, b in hits:
        k = a, b
        if obs[k] >= means[k]:
            continue
        stronger = [(raw[h], h) for h in hits if (a == h[0] or b == h[1])
                    and obs[h] > means[h] and raw[h] < raw[k]]
        if stronger:
            hidden[k] = min(stronger)[1]
    return hidden


def filter_hits(obs, expected, hits, ref):
    return displaced(obs, expected, hits, {k: ref[k][obs[k]][2] for k in hits})


def check(mutation):
    fake = {"ab": 9, "ac": 1, "db": 2, "ba": 2, "ae": 3, "af": 8, "gc": 10}
    raw = dict(zip(fake, [2, 3, 4, 5, 2, 6, 1]))
    if mutation == "tie":
        raw["ae"] += 1
    def key(values):
        return {tuple(k): v for k, v in values.items()}
    hidden = displaced(key(fake), key({k: 5 for k in fake}), set(key(fake))-{("g", "c")}, key(raw))
    if hidden != {("a", "c"): ("a", "b"), ("d", "b"): ("a", "b")}:
        raise ValueError("strict displacement fixture failed")
    fixture(False)
    with redirect_stdout(StringIO()):
        ex.demo()
    pos.fixture("")
    if tails({0: 1, 1: 3, 2: 6})[0] != (1, Fraction(1, 10), Fraction(1, 5)):
        raise ValueError("exact tail fixture failed")
    # The second rank clears the threshold even though the first misses its own.
    values = [Fraction(i, 1000) for i in (16, 19, 50, 500)]
    hits, adj = bh(values, LEVEL if mutation != "bh" else LEVEL/4)
    if hits != {0, 1} or adj[0] != adj[1] or adj[1] != Fraction(38, 1000):
        raise ValueError("BH step-up fixture failed")


def rounded(x):
    return int(x + Fraction(1, 2))


def swap_choices(p, target, others):
    # Only an endpoint of a new target edge can add that edge.
    a, b = target
    if a not in p or b not in p:
        return []
    before = p.count(a+b)
    found = []
    for i in range(2, len(p)-2):
        for j in range(i+1, len(p)-1):
            if p[i] == p[j] or not (p[i] in target or p[j] in target):
                continue
            q = p[:i]+p[j]+p[i+1:j]+p[i]+p[j+1:]
            if q.count(a+b) == before+1 and all(p.count(x+y) == q.count(x+y) for x, y in others):
                found.append(q)
    return found


def triple(base, targets, rng):
    text = base.copy()
    order = list(targets)
    rng.shuffle(order)
    obs = count(text)
    for pair in order:
        if obs[pair] > targets[pair]:
            return None
        others = [k for k in order if k != pair]
        options = {i: swap_choices(p, pair, others) for i, p in enumerate(text)}
        for _ in range(targets[pair] - obs[pair]):
            choices = [i for i, values in options.items() if values]
            if not choices:
                return None
            idx = rng.choice(choices)
            text[idx] = rng.choice(options[idx])
            options[idx] = swap_choices(text[idx], pair, others)
    return text


def validate(base, text, targets, mutation):
    for p, q in zip(base, text, strict=True):
        if p[:2] != q[:2] or p[-1] != q[-1] or sorted(p[2:-1]) != sorted(q[2:-1]):
            raise ValueError("plant moved a fixed line or changed an inventory")
    counts = count(text)
    if mutation == "target":
        counts[next(iter(targets))] -= 1
    if any(counts[k] != v for k, v in targets.items()):
        raise ValueError("planted count differs")
    return counts


def audit_hits(obs, ref, hits, mutation):
    # Cross-check the step-up cutoff using integer cumulative rank comparisons.
    p = {k: ref[k][obs[k]][2] for k in ref}
    cut = max((v for v in p.values() if 20*len(p)*v <= sum(w <= v for w in p.values())),
              default=-1)
    direct = {k for k, v in p.items() if v <= cut}
    if mutation == "cutoff":
        direct.clear()
    if hits != direct:
        raise ValueError("multiple-testing cutoff mismatch")


def calibration(paras, ref, expected, mutation, diagnostic):
    rng = Random(658)
    eligible = {k: rounded(expected[k]+26) for k in ref if rounded(expected[k]+26) in ref[k]}
    table("Joint controls on ZL", "Trial Attempts Pairs Targets Recovered Additional Null-hits")
    success = extras = clean = removed = 0
    for trial in range(1, 21):
        base = study.shuffled(paras, rng)
        null, _ = tests(count(base), ref)
        clean += not null
        for attempt in range(1, 101):
            keys = rng.sample(list(eligible), 3)
            targets = {k: eligible[k] for k in keys}
            text = triple(base, targets, rng)
            if text is not None:
                break
        else:
            raise SystemExit("No jointly feasible triple in 100 attempts")
        obs = validate(base, text, targets, mutation)
        hits, _ = tests(obs, ref)
        audit_hits(obs, ref, hits, mutation)
        hidden = filter_hits(obs, expected, hits, ref) if "--original" not in sys.argv else {}
        removed += len(hidden)
        for k in sorted(hits.difference(keys)):
            a, b = k
            common = any(x == a or y == b for x, y in keys)
            record = (trial, label(k), obs[k], f"{float(expected[k]):.3f}",
                      "excess" if obs[k] > expected[k] else "shortage", "yes" if common else "no")
            if "--original" not in sys.argv:
                record += (f"{float(ref[k][obs[k]][2]):.6g}", label(hidden[k]) if k in hidden else "—",
                           f"{float(ref[hidden[k]][obs[hidden[k]]][2]):.6g}" if k in hidden else "—")
            diagnostic.append(record)
        recovered = len(hits.intersection(keys))
        extra = len(hits.difference(keys).difference(hidden))
        success += recovered == 3
        extras += extra
        row(trial, attempt, ", ".join(map(label, keys)), ", ".join(map(str, targets.values())),
            recovered, extra, len(null))
    print(f"\nAll three found in {success}/20. Mean additional calls {extras/20:.2f}. "
          f"No unplanted calls in {clean}/20. Triple candidate pool {len(eligible)}.")
    if "--original" not in sys.argv:
        print(f"\nDisplaced {removed} of {removed+extras} additional calls. {extras} remain.")
        table("Audit with amendment", "Trial Pair Count Mean Direction Shared-with-plant Raw-p Displaced-by Stronger-p")
        for record in diagnostic:
            row(*record)
    return success >= 18 and extras <= 20 and clean >= 18


def single_setup(paras, pair):
    indices, selected, fixed = [], [], 0
    for i, p in enumerate(paras):
        if not all(g in p for g in pair):
            continue
        binary = mapped(p, pair)
        possible = {f for f, r in ex.distribution(binary)}
        if len(possible) == 1:
            fixed += next(iter(possible))
        else:
            indices.append(i)
            selected.append(binary)
    return indices, selected, fixed, ex.conditional_tables(selected, "forward")


def single_draw(paras, pair, goal, setup, rng):
    indices, selected, fixed, tables = setup
    text = study.shuffled(paras, rng)
    placed = ex.condition(selected, "forward", goal-fixed, tables, rng)
    for i, arrangement in zip(indices, placed, strict=True):
        p = text[i]
        # The shuffle makes the non-pair symbols exchangeable in all unfilled slots.
        rest = iter(g for g in p[2:-1] if g not in pair)
        x, y = pair
        mid = "".join(x if g == "q" else y if g == "c" else next(rest)
                      for g in arrangement[2:-1])
        text[i] = p[:2]+mid+p[-1]
    return text


def power(paras, ref, expected):
    rng = Random(658)
    result = {}
    table("ZL single-pair controls", "Pair Mean Target Maximum Feasible Detected Rate")
    for k in ref:
        goal = rounded(expected[k]*Fraction(17, 10))
        hits = 0
        if goal in ref[k]:
            setup = single_setup(paras, k)
            for _ in range(20):
                text = single_draw(paras, k, goal, setup, rng)
                obs = validate(paras, text, {k: goal}, "")
                passed, _ = tests(obs, ref)
                hits += k in passed and obs[k] > expected[k]
        result[k] = hits
        row(label(k), f"{float(expected[k]):.4f}", goal, max(ref[k]), goal in ref[k],
            hits, f"{hits/20:.0%}")
    powered = [k for k, n in result.items() if n >= 16]
    print(f"\nAt least 16/20 for {len(powered)} pairs. " + ", ".join(map(label, powered)) + ".")
    return result

def orientation(paras, pair, observed):
    x, y = pair
    masses = (pos.conditional(mapped(p, pair), False) for p in paras if x in p and y in p)
    dist = pos.orientation(masses)
    return Fraction(sum(m for f, m in dist.items() if f >= observed), sum(dist.values()))


def measure(name, paras, ref, expected):
    obs = count(paras)
    hits, adj = tests(obs, ref)
    hidden = filter_hits(obs, expected, hits, ref)
    audit_hits(obs, ref, hits, "")
    table(name, "Above Below Observed Expected Ratio Upper Lower Two-sided BH-p Pass Orientation-upper Displaced-by")
    result = {}
    for k in ref:
        n, e = obs[k], expected[k]
        raw = ref[k][n]
        po = orientation(paras, k, n)
        row(NAME[k[0]], NAME[k[1]], n, f"{float(e):.6f}", f"{float(n/e):.4f}" if e else "—",
            *(f"{float(z):.8g}" for z in (*raw, adj[k])), "yes" if k in hits else "no", f"{float(po):.8g}",
            label(hidden[k]) if k in hidden else "—")
        result[k] = ((int(n > e)-int(n < e)) if k in hits else 0, n, float(e), float(adj[k]), k in hidden)
    return result


def report(readings, power_hits):
    zl, gc2a, it = readings
    raw = [k for k in zl if zl[k][0] and zl[k][0] == gc2a[k][0]]
    rep = [k for k in raw if not zl[k][-1] and not gc2a[k][-1]]
    print(f"\nSame direction before displacement filter: {len(raw)}. After: {len(rep)}.")
    table("Replications", "Above Below Direction ZL-O ZL-E ZL-BH GC-O GC-E GC-BH IT-O IT-E IT-BH Power-hits")
    for k in rep:
        fields = []
        for values in readings:
            _, n, e, q, _ = values[k]
            fields.extend((n, f"{e:.3f}", f"{q:.6g}"))
        row(NAME[k[0]], NAME[k[1]], "excess" if zl[k][0] > 0 else "shortage", *fields, power_hits[k])
    if len(rep) >= 16:
        verdict = "Spread"
    elif len(rep) <= 8 and PRIOR.issubset(rep):
        verdict = "Few" if sum(n >= 16 for n in power_hits.values()) >= 16 else "Undecided, underpowered"
    else:
        verdict = "Between"
    print(f"\n{verdict}. {len(rep)}/{len(zl)} replicate.")


def main(repo, dl, mutation):
    check(mutation)
    gc.shares.old.vx.setup(repo, dl)
    folder = repo / "voynich_20261028/data"
    path = folder / "ZL3b-n.txt"
    blind = load(path)
    expected = means(blind)
    if not (ROOT / "plan.md").read_text().endswith(listing(expected)+"\n"):
        raise ValueError("eligibility list changed")
    pairs = [k for k in PAIRS if expected[k] >= 5]
    ref = profile(blind, pairs, expected)
    zl = load(path, False)
    with TemporaryDirectory(dir=ROOT) as tmp:
        rendered = Path(tmp) / "GC-eva.txt"
        gc.iv.render(dl / "ivtff/GC2a-n.txt", gc.mapping.tables()["GC"], rendered)
        third = load(rendered, False)
    print("# T658 · Directed line openings")
    table("Reference controls", "Reading Forward Reverse")
    for name, data, saved in (("ZL3b", zl, (63, 23)), ("GC2a", third, (62, 25))):
        counts = ex.totals([mapped(p, ("q", "C")) for p in data])
        if mutation == "reverse":
            counts = counts[::-1]
        if counts != saved:
            raise ValueError("q above ch baseline differs")
        row(name, *counts)
    diagnostic = []
    passed = calibration(blind, ref, expected, mutation, diagnostic)
    recovery = power(blind, ref, expected)
    if not passed and "--original" not in sys.argv:
        raise SystemExit("amended joint calibration failed")
    if not passed:
        print("\nJoint calibration failed. Manuscript scores withheld.")
        table("Extra calls in planted trials, post hoc", "Trial Pair Count Mean Direction Shared-row-or-column")
        for record in diagnostic:
            row(*record)
        raise SystemExit("joint calibration failed")
    readings = [measure("ZL3b", zl, ref, expected)]
    for name, data in (("GC2a", third), ("IT2a", load(folder / "IT2a-n.txt", False))):
        e = means(data)
        readings.append(measure(name, data, profile(data, pairs, e), e))
    report(readings, recovery)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[4]),
         next((s.split("=")[1] for s in sys.argv if s.startswith("--mutate=")), ""))
