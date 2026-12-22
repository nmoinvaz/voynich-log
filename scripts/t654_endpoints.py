"""Right-align line endings regardless of word counts. See results/t654/plan.md."""
from fractions import Fraction
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t653_agreement as old
from t653_agreement import gc, row, table


def readable(words, i):
    return all(w and w[i] is not None for w in words)


def included(words):
    if not readable(words, 0) or len({len(w) for w in words}) != 1:
        return False
    return any(readable(words, i) for i in range(1, len(words[0])))


def compare(stream, keys, mutate=False):
    result = {}
    for k in keys:
        triple = stream[k]
        if readable(triple, 0) and readable(triple, -1):
            j = len(triple[0])-1 if mutate else -1
            result[k] = {0: len({w[0] for w in triple}) == 1, 1: len({w[j] for w in triple}) == 1}
    return result


def fixture(mutation):
    data = {1: ("qt", "qot", "qdt"), 2: ("qt", "dt", "qt"), 3: ("qt", "qt", ("q", None)),
            4: ("qt", "qt", "qt"), 5: ("t", "t", "t"), 6: ("qt", None, "qt")}
    expected = {1: {0: True, 1: True}, 2: {0: False, 1: True}, 4: {0: True, 1: True},
                5: {0: True, 1: True}}
    if compare(data, data, mutation == "left") != expected:
        raise ValueError("right alignment fixture failed")
    if [k for k in data if included(data[k])] != [2, 4]:
        raise ValueError("partition fixture failed")


def controls(zl, language, mutation):
    rng = Random(654)
    valid = {k: w for k, w in zl.items() if w and w[0] and w[-1]}
    stream = {k: (w, w, w) for k, w in valid.items()}
    if mutation == "self":
        k = next(iter(valid))
        w = valid[k]
        stream[k] = (w, w, ("error", *w[1:]))
    a, n, b, m = old.aggregate(compare(stream, stream)).sum(0)
    if a != n or b != m or n != len(valid):
        raise ValueError("self alignment failed")
    starts = [(k, 0) for k in valid]
    positions = [(k, i) for k, w in valid.items() for i, g in enumerate(w) if g]
    pools = {lg: [w[0] for k, w in valid.items() if language[k] == lg] for lg in "AB"}
    alternatives = {(lg, g): [h for h in values if h != g]
                    for lg, values in pools.items() for g in set(values)}
    draws = [[], []]
    for _ in range(20):
        for j, ids in enumerate((starts, positions)):
            copy = {k: list(w) for k, w in valid.items()}
            for k, i in rng.sample(ids, (len(ids)+10)//20):
                if mutation == "plant" and j == 0:
                    continue
                lg = language[k]
                copy[k][i] = rng.choice(alternatives.get((lg, copy[k][i]), pools[lg]))
            stream = {k: (w, w, copy[k]) for k, w in valid.items()}
            draws[j].append(old.gap(old.aggregate(compare(stream, stream)).sum(0)))
    hits = sum(v <= -4 for v in draws[0])
    clean = sum(abs(v) < 2 for v in draws[1])
    table("Controls in percentage points", "Change Trials Min-gap Max-gap Passes")
    row("None", 1, 0, 0, f"{a}/{n} and {b}/{m}")
    for label, values, passes in zip(("Opening", "All"), draws, (hits, clean)):
        row(label, 20, f"{min(values):+.3f}", f"{max(values):+.3f}", passes)
    if hits < 20 or clean < 18:
        raise SystemExit("endpoint controls failed")


def coverage(stream, language):
    table("Coverage", "Section ZL Readable-start Fraction Included Both-ends-in Excluded Both-ends-out")
    for lg in ("A", "B", "AB"):
        lines = [v for k, v in stream.items() if language[k] in lg]
        n = sum(readable(v, 0) for v in lines)
        inside = sum(included(v) for v in lines)
        used = [v for v in lines if readable(v, 0) and readable(v, -1)]
        eligible = sum(included(v) for v in used)
        row(lg, len(lines), n, f"{n/len(lines):.3%}", inside, eligible,
            len(lines)-inside, len(used)-eligible)


def unanimous(stream, original, ref):
    keep = {k for k, words in stream.items() if readable(words, 0) and len({w[0] for w in words}) == 1}
    values = old.shares([line for k, line in original.items() if k in keep])
    saved = (gc.RESULTS / "t653/tables.md").read_text()
    table("Unanimous openings on all lines", "Section Glyph T632 Open/total Share Change Within-20%")
    for key, (k, n) in values.items():
        if f"| All-unanimous | {key[0]} | {key[1]} | {float(Fraction(*ref[key])):.3%} | {k}/{n} |" not in saved:
            raise ValueError("T653 unanimous counts changed")
        base = Fraction(*ref[key])
        change = Fraction(k, n)/base - 1
        row(*key, f"{float(base):.3%}", f"{k}/{n}", f"{k/n:.3%}", f"{float(change):+.2%}",
            "yes" if abs(change) <= Fraction(1, 5) else "no")


def main(repo, dl, mutation):
    gc.shares.old.vx.setup(repo, dl)
    fixture(mutation)
    path = repo / "voynich_20261028/data/ZL3b-n.txt"
    headers, raw = old.read(path)
    zl = {k: w for k, w in raw.items() if headers[k[0]].get("L") in ("A", "B")}
    language = {k: headers[k[0]]["L"] for k in zl}
    print("# T654 · Agreement on first and last words")
    controls(zl, language, mutation)
    original, ref = old.baseline(path, zl, language)
    _, it = old.read(path.with_name("IT2a-n.txt"))
    _, gc_map = old.read(dl / "ivtff/GC2a-n.txt", gc.mapping.tables()["GC"])
    stream = {k: (w, it.get(k), gc_map.get(k)) for k, w in zl.items()}
    inside = [k for k, words in stream.items() if included(words)]
    outside = [k for k, words in stream.items() if not included(words)]
    reference = compare(stream, inside)
    sign = old.gap(old.aggregate(reference).sum(0))
    if len(inside) != 1876 or sign * (-1 if mutation == "sign" else 1) <= 0:
        raise ValueError(f"included control failed ({len(inside)} lines, gap {sign:+.4f})")
    print(f"\nIncluded first-minus-last sign check passed on {len(reference)} lines.")
    rest = compare(stream, outside)
    unequal = {k: v for k, v in rest.items() if min(map(len, stream[k])) >= 2
               and len(set(map(len, stream[k]))) > 1}
    coverage(stream, language)
    table("Gap and bootstrap interval in percentage points",
          "Sample Section Pages Lines Single First First-% Last Last-% Gap Low High Result")
    for name, selected in (("Included", reference), ("Excluded", rest), ("Unequal-multi", unequal)):
        for lg in ("A", "B", "AB"):
            group = {k: v for k, v in selected.items() if language[k] in lg}
            single = sum(any(len(w) == 1 for w in stream[k]) for k in group)
            pages, (a, n, b, m), delta, lo, hi, verdict = old.bootstrap(group)
            row(name, lg, pages, n, single, f"{a}/{n}", f"{a/n:.3%}", f"{b}/{m}",
                f"{b/m:.3%}", f"{delta:+.3f}", f"{lo:+.3f}", f"{hi:+.3f}", verdict)
    unanimous(stream, original, ref)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[4]),
         next((s.split("=")[1] for s in sys.argv if s.startswith("--mutate=")), ""))
