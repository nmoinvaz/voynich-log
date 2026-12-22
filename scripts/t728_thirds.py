"""Compare GC three-way divisions with two-way divisions on fixed lines."""
import argparse
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t722_kinds as old
from t722_kinds import edits, prev, prior, row, table
import t728_gaps as gap

ROOT = Path(__file__).resolve().parents[1] / "results/t728"
SUBGROUPS = ("thirds", "remaining")
kind = edits.classify


def classify(nz, ng):
    original = kind(nz, ng)
    if original != "complex":
        return original
    return "thirds" if (nz, ng) == (1, 3) else "remaining"


def fixture(mutation):
    old.fixture("")
    gap.fixture(mutation)
    z = prior.map_words(("chab", "cdef", "g", "h", "ij", "k"))
    g = prior.map_words(("ch", "a", "b", "c", "d", "e", "f", "gh", "i", "jk"))
    with patch.object(edits, "classify", classify):
        a, left = edits.restore(z, g, ("thirds" if mutation != "edit" else "remaining",))
        b, right = edits.restore(z, g, ("remaining",))
        if (a != z[:1]+g[3:] or b != g[:3]+z[1:2]+g[7:]
                or left != Counter(thirds=1) or right != Counter(remaining=1)):
            raise ValueError("subgroup restoration failed")


def capture(path, function, *args):
    stream = StringIO()
    with redirect_stdout(stream):
        value = function(*args)
    if (old.ROOT / path).read_bytes() != stream.getvalue().encode():
        raise ValueError(f"previous {path} differs")
    return value


def reference(dl):
    # Record the exact selected keys while running the unmodified line checks.
    ids = {}
    audit = old.audit

    def record(sec, i, keys, *args):
        audit(sec, i, keys, *args)
        if i == 0:
            ids[sec] = keys

    with TemporaryDirectory(dir=ROOT) as folder, patch.object(old, "audit", record):
        data, native = old.load(dl, Path(folder))
    controls = capture("control.md", old.zero, data)
    capture("tables.md", old.report, data, controls, native)

    def inventory():
        print("# T722 · Descriptive inventory")
        old.describe(data, native)
    capture("complex.md", inventory)
    return data, controls, ids


def gate(dl):
    data, controls, ids = reference(dl)
    gc_file = dl / "ivtff/GC2a-n.txt"
    records = {}
    for loc in prev.gc.iv.read(gc_file)[1]:
        if loc["ltype"].startswith("P"):
            key = loc["page"], loc["num"]
            if key in records:
                raise ValueError("duplicate locus")
            records[key] = loc["seps"]
    total = sum(s.count(",") for s in records.values())
    if total != 2242:
        raise ValueError("paragraph inventory differs")
    print("# T728 · Controls")
    print(f"\nT722 control, tables and complex inventory reproduced byte for byte. GC paragraph commas {total}.")
    table("Complex restoration", "Section Lines Thirds Remaining Joint-match")
    interventions = {}
    for sec, (zl, gc, _, split) in data.items():
        together, _ = edits.edit(zl, gc, ("complex",), split[0])
        with patch.object(edits, "classify", classify):
            both, counts = edits.edit(zl, gc, SUBGROUPS, split[0])
            expected = {"A": (10, 9), "B": (65, 3)}[sec]
            n = tuple(sum(c[label] for _, c in counts) for label in SUBGROUPS)
            if n != expected or both != together:
                raise ValueError("joint restoration failed")
            for label in SUBGROUPS:
                changed, group = edits.edit(zl, gc, (label,), split[0])
                if [(p, c[label]) for p, c in group] != [(p, c[label]) for p, c in counts]:
                    raise ValueError("single subgroup inventory differs")
                interventions[sec, label] = changed
        row(sec, len(ids[sec]), *n, "yes")
    return data, controls, ids, records, interventions


def main(dl, args):
    fixture(args.mutate)
    gate(dl)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--control", action="store_true", required=True)
    parser.add_argument("--mutate", choices=("edit", "it", "page", "comma", "edge"))
    main(Path(sys.argv[4]), parser.parse_args(prev.ARGS))
