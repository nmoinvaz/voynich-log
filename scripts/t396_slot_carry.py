"""T396: when the scribe moves to the next word, which columns of his slot table carry over?
Slots as T395 (Stolfi's layers). Pairs: consecutive conforming words inside a line. Per slot, carry = share of pairs whose two words
hold the same value in that slot, as O/E against 200 copies with each line's words shuffled (keeps each line's and page's mix).
Step = number of slots that differ between the two words; the one-slot-step share as O/E. For one-slot steps, order = the share of
the changing slot's transitions that go to that value's commonest successor, as O/E against the same shuffles.
Generators (pairs counted the same way, poured into ZL A's line lengths): odometer (rings = slots with ZL A's values in order of use;
each word turns the crust-suffix ring one step, carrying into the next ring on a wrap); copy-modify (each word copies the previous word
(probability .6) or one of the 8 before it and redraws one slot from ZL A's marginals, a slot-level stand-in for Timm's self-citation); independent columns (every slot
drawn from ZL A's marginals). The Timm generator text in its own lines is reported.
Rule, fixed before running. Controls: the odometer is "odometer-like" (order >= .5 and order O/E >= 1.5); copy-modify is
"copy-like" (carry O/E >= 1.2 in >= 3 of 5 slots) and not odometer-like; independent columns have every carry O/E in .9-1.1 and
order O/E in .9-1.1. Voynich (ZL, IT2a x A, B): the same three labels, each only if it holds in all four cells; "fresh
choice" if every slot's carry O/E is in .9-1.1; otherwise undecided (with the slots that carry over reported).
Usage: t396_slot_carry.py REPO BIBLES WORK DL OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
import vx  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t395_slot_columns import SLOTS, parse  # noqa: E402

FILES = {"ZL": "voynich_20261028/data/ZL3b-n.txt", "IT": "voynich_20261028/data/IT2a-n.txt"}
NSH, SEED = 200, 396


def stats(lns):
    """lns: lines as lists of slot tuples (None for non-conforming words)."""
    same, steps, n = [0] * 5, collections.Counter(), 0; trans = collections.defaultdict(collections.Counter)
    for l in lns:
        for a, b in zip(l, l[1:]):
            if a is None or b is None: continue
            n += 1; d = [i for i in range(5) if a[i] != b[i]]; steps[len(d)] += 1
            for i in range(5): same[i] += a[i] == b[i]
            if len(d) == 1: trans[(d[0], a[d[0]])][b[d[0]]] += 1
    tot = sum(sum(c.values()) for c in trans.values())
    order = sum(max(c.values()) for c in trans.values()) / tot if tot else 0.
    return [s / n for s in same], steps[1] / n, order, n


def measure(lns, rnd):
    carry, one, order, n = stats(lns); nc, no, nr = [[] for _ in range(5)], [], []
    for _ in range(NSH):
        c, o, r, _ = stats([rnd.sample(l, len(l)) for l in lns]); nr.append(r)
        for i in range(5): nc[i].append(c[i])
        no.append(o)
    oe = [carry[i] / statistics.mean(nc[i]) if statistics.mean(nc[i]) else float("nan") for i in range(5)]
    return dict(oe=oe, one=one / statistics.mean(no), order=order, ooe=order / (statistics.mean(nr) or 1), n=n)


def label(r):
    if r["order"] >= .5 and r["ooe"] >= 1.5: return "odometer-like"
    if sum(x >= 1.2 for x in r["oe"]) >= 3: return "copy-like"
    if all(.9 <= x <= 1.1 for x in r["oe"]): return "fresh choice"
    return "undecided"


def shape(lengths, words):
    out, k = [], 0
    for n in lengths: out.append(words[k:k + n]); k += n
    return out


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); rnd = random.Random(SEED)
    cells = {}
    for k, f in FILES.items():
        L = lines(repo / f)
        for lg in "AB": cells[f"Voynich {k} {lg}"] = [[parse(list(w)) for w in l[2]] for l in L if l[0] == lg]
    za = cells["Voynich ZL A"]; lens = [len(l) for l in za]; N = sum(lens); rows = [x for l in za for x in l if x]
    cols = list(zip(*rows)); vals = [[v for v, _ in collections.Counter(c).most_common()] for c in cols]
    pos, odo = [0] * 5, []
    for _ in range(N):
        odo.append(tuple(vals[i][pos[i]] for i in range(5))); i = 4
        while i >= 0:
            pos[i] = (pos[i] + 1) % len(vals[i])
            if pos[i]: break
            i -= 1
    cm = [tuple(rnd.choice(c) for c in cols) for _ in range(8)]
    for _ in range(N - 8):
        w = list(cm[-1] if rnd.random() < .6 else rnd.choice(cm[-9:-1])); s = rnd.randrange(5); w[s] = rnd.choice(cols[s]); cm.append(tuple(w))
    ind = [tuple(rnd.choice(c) for c in cols) for _ in range(N)]
    gens = {"Odometer": shape(lens, odo), "Copy-modify": shape(lens, cm), "Independent columns": shape(lens, ind)}
    tl = [[parse(vx.glyphs(w)) for w in l.split() if w.isalpha()] for l in open(repo / "voynich_phase6/data/timm_generated_text.txt") if not l.startswith("#")]
    res = {n: measure(l, rnd) for n, l in gens.items()}; res["Timm generator (own lines)"] = measure([l for l in tl if l], rnd)
    ok = label(res["Odometer"]) == "odometer-like" and label(res["Copy-modify"]) == "copy-like" and \
        all(.9 <= x <= 1.1 for x in res["Independent columns"]["oe"]) and .9 <= res["Independent columns"]["ooe"] <= 1.1
    for n, l in cells.items(): res[n] = measure(l, rnd)
    md = ["## T396: which slot columns carry over to the next word?\n", "Carry O/E per slot against each line's words shuffled (200 copies).\n",
          "| Text | Pairs | " + " | ".join(SLOTS) + " | One-slot steps O/E | Order | Order O/E | Label |", "|---|---:|" + "---:|" * 8 + "---|"]
    for n, r in res.items(): md.append(f"| {n} | {r['n']:,} | " + " | ".join(f"{x:.2f}" for x in r["oe"]) + f" | {r['one']:.2f} | {r['order']:.2f} | {r['ooe']:.2f} | {label(r)} |")
    labs = {label(res[n]) for n in cells}
    verdict = "control-failed" if not ok else labs.pop() if len(labs) == 1 else "undecided"
    md.append(f"\nControls: {'pass' if ok else 'FAIL'}. Verdict: {verdict}.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
