"""Vertical alignment of initials in the frozen manuscript panel."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from random import Random
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t389_panel as panel
import t357_null_audit as audit
import t371_echo_direction as injection
import t663_lines as src

OUT = Path(__file__).resolve().parents[1] / "results/t694"
RATE = .0191


def check(condition, message):
    if not condition:
        raise ValueError(message)


def row(*cells):
    print("|", " | ".join(map(str, cells)), "|", flush=True)


def head(*cells):
    row(*cells)
    row(*(["---"] * len(cells)))


def groups(pairs):
    by = defaultdict(list)
    for key, u, w in pairs:
        by[key].append((u[0], w[0]))
    return by


def intervals(lines):
    pairs = audit.collect(lines, Random(358))
    pages = {p: np.zeros((3, 2)) for _, p, *_ in lines}
    for j, d in enumerate((0, -2, 2)):
        for (page, _, _), group in groups(pairs[f"d{d}"]).items():
            a, b = map(Counter, zip(*group))
            pages[page][j, 0] += sum(u == w for u, w in group)
            pages[page][j, 1] += sum(a[x] * b[x] for x in a) / len(group)
    r = Random(1694)
    indices = [r.choices(range(len(pages)), k=len(pages)) for _ in range(2000)]
    totals = np.array(list(pages.values()))[indices].sum(axis=1)
    check((totals[:, :, 1] > 0).all(), "empty bootstrap denominator")
    central, left, right = (totals[:, :, 0] / totals[:, :, 1]).T
    peak = central - (left + right) / 2
    return [f"[{lo:.6f}, {hi:.6f}]" for lo, hi in np.percentile([central, peak], [2.5, 97.5], axis=1).T]


def observed(name, lines):
    score = panel.item6({"L": lines})
    s = score["res"]
    bounds = intervals(lines)
    row(name, len(set(l[1] for l in lines)), s["n"], *(f"{s['oe'][d]:.6f}" for d in panel.VE.DS),
        bounds[0], f"{s['z0']:.6f}", f"{s['peak']:.6f}", bounds[1], "yes" if score["positive"] else "no")
    return s


def heading():
    head("Text", "Pages", "Pairs", "−2", "−1", "0", "+1", "+2", "0 page 95%", "z at 0", "Peak", "Peak page 95%", "Positive")


def reference(repo):
    lines = panel.J.lines(repo / panel.ZL)
    print("# ZL3b-n pooled reference\n")
    heading()
    s = observed("ZL", lines)
    check(s["n"] == 19984 and round(s["peak"], 3) == .053 and round(s["z0"], 1) == 7.1, "ZL reference")
    # The initial-match statistic and shuffles coincide with the pooled calibration.
    r = Random(371)
    pairs = audit.collect(lines, r)["d0"]
    o = sum(u[0] == w[0] for _, u, w in pairs)
    n, oe, _, _ = audit.oe(pairs, r, lambda w: w[0])
    expected = o / oe
    rate = (o - expected) / (n * (1 - expected / n))
    print("\n## Copy rate from T371's shuffle\n")
    head("Pairs", "Matches", "Expected", "Excess", "Rate", "Plant")
    row(n, o, f"{expected:.3f}", f"{o - expected:.3f}", f"{rate:.9f}", RATE)
    check(o == 3574 and round(o - expected) == 319 and round(rate, 4) == RATE, "copy rate")


def manuscripts(dl, mutation, single=None):
    selected = src.frozen(dl, mutation)
    with redirect_stdout(StringIO()):
        original = src.src.old.parse(dl, None)
        original.update(src.src.panel(dl)[0])
    for name, blocks in src.manuscripts(dl, selected if single is None else [single]):
        lines, mirror, counts = [], [], Counter()
        for page, block, vocab in blocks:
            projected = []
            mirror.append(projected)
            for i, (_, words, *_) in enumerate(block):
                first, reason = src.boundary(block, i, vocab)
                counts["lines"] += 1
                if reason:
                    counts[reason] += 1
                    words = words[1:]
                if not words:
                    continue
                counts["first" if first else "later"] += 1
                projected.append((first, [w[0] for w in words]))
                lines.append(("M", page, list(map(tuple, words)), [False]*len(words), first, False))
            if projected:
                lines[-1] = (*lines[-1][:-1], True)
        if mutation == "adapter":
            mirror.pop()
        check(original[name] == mirror, f"{name} block mismatch")
        check(tuple(counts[s] for s in ("lines", "first", "later", "marked", "guessed")) == selected[name],
              f"{name} inventory mismatch")
        yield name, lines


def indexed(lines):
    ids = iter(range(sum(len(line[2]) for line in lines)))
    slots = [(a, p, [(next(ids),) + w[1:] for w in words], gaps, start, end)
             for a, p, words, gaps, start, end in lines]
    r = Random(358)
    pairs = audit.collect(slots, r)
    return slots, {d: groups(pairs[f"d{d}"]) for d in panel.VE.DS}, r


def initials(lines):
    return [w[0] for line in lines for w in line[2]]


def trials(lines, slots, central, rng, states=None):
    letters = initials(lines)
    strata = []
    for pairs in central.values():
        lower = [j for _, j in pairs]
        strata.append((lower, sorted(letters[j] for j in lower)))
    for _ in range(20):
        for lower, ordered in strata:
            shuffled = ordered.copy()
            rng.shuffle(shuffled)
            for j, letter in zip(lower, shuffled):
                letters[j] = letter
        base = [(a, p, [(letters[w[0]],) + w[1:] for w in words], gaps, start, end)
                for a, p, words, gaps, start, end in slots]
        if states is not None:
            states.append(rng.getstate())
        yield base, injection.inject(base, RATE, 0., rng)


def first_plant(dl):
    name, lines = next(manuscripts(dl, None, "F1"))
    slots, strata, _ = indexed(lines)
    _, plant = next(trials(lines, slots, strata[0], Random(694)))
    return panel.item6({"L": plant})


def controls(lines, library, toy=False, mutation=None):
    from t694_batch import measure

    slots, strata, rng = indexed(lines)
    columns = []
    for base, plant in trials(lines, slots, strata[0], Random(694)):
        if not columns and toy:
            target = panel.item6({"L": plant})
        columns.extend([initials(base), initials(plant)])
    if mutation == "stream":
        rng.random()
    results = list(measure(strata, rng, columns, library))
    if toy:
        check(results[1] == target, "toy item6 mismatch")
    return results


def fixture(library, mutation):
    rng = Random(7694)
    lines = [("M", i // 12, [tuple(rng.choices("abcdef", k=rng.randint(2, 6)))
                              for _ in range(10)], [], i % 12 == 0, i % 12 == 11)
             for i in range(24)]
    controls(lines, library, True, mutation)
    rule = (lambda n: n >= 15) if mutation == "cut" else allowed
    check(not rule(15) and rule(16), "threshold")


def allowed(count):
    return count >= 16


def gate(dl, library, mutation):
    fixture(library, mutation)
    print("# Control trials\n\nToy equivalence passed. F1 trial 1 must match the original plant.\n")
    for name, lines in manuscripts(dl, mutation):
        results = controls(lines, library)
        if name == "F1":
            check(str(results[1]) == (OUT / "plant.txt").read_text().strip(), "F1 item6 mismatch")
        print(f"\n## {name}\n")
        head("Trial", "Base z", "Base peak", "Base positive", "Plant O/E", "Plant z", "Plant peak", "Plant positive")
        for i, (base, plant) in enumerate(zip(results[::2], results[1::2]), 1):
            b, p = base["res"], plant["res"]
            row(i, f"{b['z0']:.6f}", f"{b['peak']:.6f}", int(base["positive"]),
                f"{p['oe'][0]:.6f}", f"{p['z0']:.6f}", f"{p['peak']:.6f}", int(plant["positive"]))
        print(name, sum(r["positive"] for r in results[1::2]), file=sys.stderr, flush=True)


def frozen_gate(dl, mutation):
    trials_by_name = {}
    for chunk in (OUT / "trials.md").read_text().split("\n## ")[1:]:
        name, *lines = chunk.strip().splitlines()
        rows = [[c.strip() for c in line.split("|")[1:-1]] for line in lines if line.startswith("| ")][2:]
        check([int(r[0]) for r in rows] == list(range(1, 21)), f"{name} missing trials")
        check(name not in trials_by_name, "duplicate manuscript")
        trials_by_name[name] = rows
    check(list(trials_by_name) == list(src.frozen(dl, None)), "incomplete gate list")
    print("# Power at a fixed copying probability\n")
    print("Base and plant calls out of 20. Mean and range use all planted peaks. ZL is the observed reference.\n")
    head("Text", "Base", "Plant", "Mean peak", "Min", "Max", "ZL peak", "Gate")
    kept = set()
    for name, rows in trials_by_name.items():
        base = sum(int(r[3]) for r in rows)
        plant = sum(int(r[7]) for r in rows)
        peaks = [float(r[6]) for r in rows]
        if allowed(plant):
            kept.add(name)
        row(name, base, plant, f"{sum(peaks)/20:.6f}", f"{min(peaks):.6f}", f"{max(peaks):.6f}",
            ".052931", "pass" if name in kept else "descriptive")
    if mutation == "freeze":
        print("extra")
    return kept


def score(dl, mutation):
    with redirect_stdout(StringIO()) as buf:
        kept = frozen_gate(dl, mutation)
    check(buf.getvalue() == (OUT / "gate.md").read_text(), "gate changed")
    print("# Observed vertical echoes\n")
    heading()
    positives = 0
    for name, lines in manuscripts(dl, mutation):
        label = name if name in kept else f"{name} (descriptive)"
        s = observed(label, lines)
        positives += name in kept and s["peak"] >= .05 and s["z0"] >= 4
    verdict = ("untestable" if not kept else "Voynich-specific against this panel" if not positives
               else "ordinary" if 4 * positives >= len(kept) else "mixed")
    print(f"\n**{verdict}** · {positives} positives among {len(kept)} passing manuscripts.")


if __name__ == "__main__":
    panel.setup(sys.argv[1], sys.argv[2], sys.argv[4])
    mode, dl = sys.argv[5], Path(sys.argv[4])
    mutation = next((arg[9:] for arg in sys.argv if arg.startswith("--mutate=")), None)
    if mode == "reference":
        reference(Path(sys.argv[1]))
    elif mode == "plant":
        print(first_plant(dl))
    elif mode == "inventory":
        for name, lines in manuscripts(dl, mutation):
            row(name, len(lines), len(set(l[1] for l in lines)))
    elif mode == "fixture":
        fixture(sys.argv[6], mutation)
    elif mode == "gate":
        gate(dl, sys.argv[6], mutation)
    elif mode == "freeze":
        frozen_gate(dl, mutation)
    elif mode == "score":
        score(dl, mutation)
    else:
        raise ValueError(mode)
