"""Controls on ZL with this recount's own draws. Usage: t1267_controls.py DL_DIR OUT_DIR"""
import bisect
import collections
import csv
import functools
import itertools
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1267_lib as lib

TRIALS = 200


def self_check():
    para = [0, 2, None, None, None, None, 1]
    brute = collections.Counter()
    for order in itertools.permutations([0, 0, 1, 2]):
        line = [0, 2] + list(order) + [1]
        brute[(sum(x == (0, 1) for x in zip(line, line[1:])),
               sum(x == (1, 0) for x in zip(line, line[1:])))] += 1
    exact = lib.joint(tuple(para), 2, 1, 1)
    assert set(brute) == set(exact)
    assert all(abs(brute[k] / 24 - exact[k]) < 1e-12 for k in brute)
    assert lib.bh([0.01, 0.02, 0.03, 0.9])[1] == [True, True, True, False]


class Design:
    def __init__(self, paras):
        self.paras = paras
        self.pairs = lib.testable(paras)
        self.means = [lib.exact_mean(paras, *p) for p in self.pairs]
        self.middle = [[i for i in range(len(p)) if i not in lib.fixed_slots(len(p))]
                       for p in paras]
        self.dists = [lib.forward_distribution(paras, *p) for p in self.pairs]
        self.pvalue = [[lib.tails(d, k)[2] for k in range(len(d))] for d in self.dists]
        self.maximum = [sum(max(f for f, _ in lib.joint(*lib.paragraph_key(p, *pair)))
                            for p in paras) for pair in self.pairs]

    def shuffled(self, rng):
        out = []
        for para, middle in zip(self.paras, self.middle):
            line = list(para)
            values = sorted(line[i] for i in middle)
            rng.shuffle(values)
            for i, value in zip(middle, values):
                line[i] = value
            out.append(line)
        return out

    def score(self, layout):
        seen = collections.Counter()
        for line in layout:
            seen.update(zip(line, line[1:]))
        counts = [seen[p] for p in self.pairs]
        raw = [table[k] for table, k in zip(self.pvalue, counts)]
        flags = lib.bh(raw)[1]
        excess = [k > m for k, m in zip(counts, self.means)]
        return flags, excess, lib.displaced(self.pairs, raw, flags, excess)


def swaps(line, middle, targets):
    """Eligible swaps per target: raise it by one and leave the other targets unchanged."""
    out = [[] for _ in targets]
    for x, i in enumerate(middle):
        for j in middle[x + 1:]:
            if line[i] == line[j]:
                continue
            edges = {k for k in (i - 1, i, j - 1, j) if 0 <= k < len(line) - 1}
            before = [(line[k], line[k + 1]) for k in edges]
            line[i], line[j] = line[j], line[i]
            after = [(line[k], line[k + 1]) for k in edges]
            line[i], line[j] = line[j], line[i]
            delta = [after.count(t) - before.count(t) for t in targets]
            if sum(delta) == 1 and sorted(delta) == [0, 0, 1]:
                out[delta.index(1)].append((i, j))
    return out


def plant_in_turn(design, layout, targets, goals, rng):
    """Fill one target at a time, picking a paragraph and then a swap inside it."""
    order = [0, 1, 2]
    rng.shuffle(order)
    counts = [lib.adjacencies(layout, *t) for t in targets]
    for t in order:
        if counts[t] > goals[t]:
            return False
        others = [targets[u] for u in order if u != t]
        cache = [swaps(line, middle, [targets[t]] + others)[0]
                 for line, middle in zip(layout, design.middle)]
        for _ in range(goals[t] - counts[t]):
            usable = [n for n, found in enumerate(cache) if found]
            if not usable:
                return False
            n = rng.choice(usable)
            i, j = rng.choice(cache[n])
            line = layout[n]
            line[i], line[j] = line[j], line[i]
            cache[n] = swaps(line, design.middle[n], [targets[t]] + others)[0]
    return True


def plant(design, layout, targets, goals, rng):
    cache = [swaps(line, middle, targets) for line, middle in zip(layout, design.middle)]
    counts = [lib.adjacencies(layout, *t) for t in targets]
    while True:
        order = [t for t in range(3) if counts[t] < goals[t]]
        if not order:
            return True
        rng.shuffle(order)
        for t in order:
            sizes = list(itertools.accumulate(len(c[t]) for c in cache))
            if sizes[-1]:
                pick = rng.randrange(sizes[-1])
                n = bisect.bisect_right(sizes, pick)
                i, j = cache[n][t][pick - (sizes[n - 1] if n else 0)]
                line = layout[n]
                line[i], line[j] = line[j], line[i]
                cache[n] = swaps(line, design.middle[n], targets)
                counts[t] += 1
                break
        else:
            return False


def joint_trials(design, out, planter):
    rng = random.Random(658)
    pool = [i for i in range(len(design.pairs))
            if design.maximum[i] >= int(design.means[i] + 0.5) + 26]
    rows = []
    for trial in range(1, TRIALS + 1):
        for attempt in range(1, 101):
            chosen = rng.sample(pool, 3)
            targets = [design.pairs[i] for i in chosen]
            goals = [int(design.means[i] + 0.5) + 26 for i in chosen]
            layout = design.shuffled(rng)
            if planter(design, layout, targets, goals, rng):
                break
        else:
            raise SystemExit("no feasible triple")
        flags, excess, moved = design.score(layout)
        extra = [i for i in range(len(design.pairs)) if flags[i] and i not in chosen]
        shared = [i for i in extra if not excess[i] and any(
            design.pairs[i][0] == a or design.pairs[i][1] == b for a, b in targets)]
        gone = [i for i in extra if i in moved]
        null_flags = design.score(design.shuffled(rng))[0]
        rows.append([trial, attempt, " ".join("->".join(t) for t in targets),
                     " ".join(map(str, goals)),
                     sum(flags[i] and excess[i] for i in chosen), len(extra), len(shared),
                     len(gone), len(extra) - len(gone), sum(null_flags)])
    write(out, "joint.csv", "trial attempts pairs targets recovered extra shared_deficits "
          "displaced remaining null_calls", rows)
    print("pool", len(pool))


def moves(pattern, i, ra, rb, ro, prev, need):
    options = ([(c, n) for c, n in enumerate((ra, rb, ro)) if n] if pattern[i] is None
               else [(pattern[i], 1)])
    for c, weight in options:
        left = [ra, rb, ro]
        if pattern[i] is None:
            left[c] -= 1
        yield (i + 1, *left, c, need - (prev == 0 and c == 1)), weight, c


@functools.lru_cache(maxsize=None)
def ways(pattern, i, ra, rb, ro, prev, need):
    if i == len(pattern):
        return int(need == 0)
    return sum(w * ways(pattern, *step)
               for step, w, _ in moves(pattern, i, ra, rb, ro, prev, need))


def sample_line(para, fixed, pair, want, rng):
    pattern, na, nb, no = lib.paragraph_key(para, *pair)

    state, code = (0, na, nb, no, -1, want), []
    while state[0] < len(pattern):
        options = list(moves(pattern, *state))
        weights = [w * ways(pattern, *step) for step, w, _ in options]
        step, _, c = rng.choices(options, weights)[0]
        state = step
        code.append(c)
    others = [para[i] for i in range(len(para)) if i not in fixed and para[i] not in pair]
    rng.shuffle(others)
    return [para[i] if i in fixed else pair[c] if c < 2 else others.pop()
            for i, c in enumerate(code)]


def single_plants(design, out):
    rng = random.Random(658)
    rows = []
    for index, pair in enumerate(design.pairs):
        mean, top = design.means[index], design.maximum[index]
        target = int(1.7 * mean + 0.5)
        feasible = target <= top
        hits = 0
        if feasible:
            dists = []
            for para in design.paras:
                key = lib.paragraph_key(para, *pair)
                dist = collections.defaultdict(float)
                for (f, _), p in lib.joint(*key).items():
                    dist[f] += p
                dists.append(lib.as_list(dist))
            suffix = [[1.0]]
            for dist in reversed(dists):
                suffix.append(lib.convolve(suffix[-1], dist))
            suffix.reverse()
            for _ in range(TRIALS):
                need, layout = target, []
                for n, para in enumerate(design.paras):
                    rest = suffix[n + 1]
                    weights = [p * rest[need - f] if 0 <= need - f < len(rest) else 0.0
                               for f, p in enumerate(dists[n])]
                    f = rng.choices(range(len(weights)), weights)[0]
                    need -= f
                    layout.append(sample_line(para, lib.fixed_slots(len(para)), pair, f, rng))
                assert need == 0 and lib.adjacencies(layout, *pair) == target
                flags, excess, _ = design.score(layout)
                hits += flags[index] and excess[index]
        rows.append([pair[0], pair[1], "%.4f" % mean, target, top, feasible, hits, TRIALS])
        print(index + 1, pair, hits, flush=True)
    write(out, "single.csv", "above below mean target maximum feasible detected draws", rows)


def write(out, name, header, rows):
    with open(os.path.join(out, name), "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)


def main(dl, out, part="all", mode="natural"):
    self_check()
    folder = os.path.join(dl, "ivtff")
    if mode == "natural":
        paras, planter = lib.paragraphs(folder, "ZL3b"), plant
    else:
        tables = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "t442",
                              "t442b_tables.json")
        paras, planter = lib.reviewed_paragraphs(folder, "ZL3b", tables), plant_in_turn
    design = Design(paras)
    os.makedirs(out, exist_ok=True)
    if part in ("all", "joint"):
        joint_trials(design, out, planter)
    if part in ("all", "single"):
        single_plants(design, out)


if __name__ == "__main__":
    main(*sys.argv[1:])
