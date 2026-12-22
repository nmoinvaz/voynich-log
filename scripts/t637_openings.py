"""T637. Line openings in GC2a through the T442 pooled EVA table."""
import json
import re
import sys
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from math import sqrt
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t442_ivtff as iv
import t442_load as mapping
import t442b_map as comparison
import t632_shares as shares
import t635_adjacent as adjacent

RESULTS = Path(__file__).resolve().parents[1] / "results"


def controls(dl, repo, table):
    # T442b used a held-out reference for each word comparison.
    report = (RESULTS / "t442/t442b_map.md").read_text()
    block = report.split("### GC (GC2a-n.txt)", 1)[1].split("\n\nFSG", 1)[0]
    pooled, zl, it = {}, {}, {}
    for unit, tail in re.findall(r"^\| `([^`]+)` \| (.*)$", block, re.M):
        _, value, _, use, a, b, _ = tail.split(" | ", 6)
        pooled[unit] = value if use == "yes" else "?"
        zl[unit], it[unit] = a, b
    if pooled != table:
        raise ValueError("T442 pooled columns differ")
    source = comparison.load(dl, "GC2a-n.txt", "GC")[1]
    print("# T637 · Line openings in GC2a\n\n## Word agreement\n")
    print("| Reference | Table | Equal-count tokens | Identity |\n|---|---|---:|---:|")
    for ref, trained, trans, expected in [("ZL", "IT2a", it, (19719, .918)),
                                          ("IT2a", "ZL", zl, (18299, .914))]:
        loci = comparison.load(dl, comparison.REFS[ref])[1]
        for row in loci.values():
            row["eva"] = ["".join(t).lower() for t in row["toks"]]
        if "--mutate=identity" in sys.argv:
            trans["9"] = "t"
        rate, n, _ = comparison.agree(comparison.rendered(source, trans), loci)
        if (n, round(rate, 3)) != expected:
            raise ValueError(f"T442 identity mismatch for {ref} ({rate}, {n})")
        print(f"| {ref} | {trained} | {n} | {rate:.3f} |")

    data = {name: list(shares.load(repo / "voynich_20261028/data" / f"{name}-n.txt"))
            for name in ("ZL3b", "IT2a")}
    estimates = {name: shares.expected(rows) for name, rows in data.items()}
    output = StringIO()
    with redirect_stdout(output):
        shares.measure(data, estimates)
    stored = (RESULTS / "t632/t632.md").read_text().split("## Opening shares", 1)[1]
    if output.getvalue().split("## Opening shares", 1)[1].strip() != stored.strip():
        raise ValueError("T632 opening tables differ")
    adjacent.fixture("--mutate=self" in sys.argv)
    return estimates["ZL3b"]


def read_line(tokens, table):
    words = [iv.eva_word(t, table) for t in tokens]
    valid = [bool(re.fullmatch("[a-z]+", w)) for w in words]
    readable = [shares.old.vx.glyphs(w) for w, ok in zip(words, valid) if ok]
    return readable, valid


def fixture(table):
    words, valid = read_line(iv.tokens("?.9.9.1")[0], table)
    if "--mutate=opening" in sys.argv:
        valid[0] = True
    if valid != [False, True, True, True] or words != [["y"], ["y"], ["ch"]]:
        raise ValueError("GC opening fixture failed")
    shares.check_line([w[0] for w in words])
    mu = shares.expected([("A", "first", "", "", words)])["A", "All", "y"]["mu"]
    if mu != Fraction(2, 3):
        raise ValueError("Toy line mean differs")


def inspect_gc(path, table):
    meta, loci = iv.read(path)
    losses = defaultdict(Counter)
    surviving = defaultdict(list)
    seen = set()
    for row in loci:
        if not row["ltype"].startswith("P"):
            continue
        page = row["page"]
        lang = meta[page].get("L", "?")
        first = page not in seen or row["pstart"]
        seen.add(page)
        words, valid = read_line(row["toks"], table)
        losses[lang, "first" if first else "later"].update(
            lines=1, initial=int(bool(valid)), missing=int(bool(valid) and not valid[0]),
            rest=len(valid[1:]), lost=valid[1:].count(False), dropped=int(not words),
            promoted=int(bool(words) and not valid[0]))
        if words:
            surviving[lang].append((words, valid[0]))
    n = sum(c["initial"] + c["rest"] for c in losses.values())
    lost = sum(c["missing"] + c["lost"] for c in losses.values())
    if (n, lost) != (36663, 685):
        raise ValueError(f"T442 token losses differ ({n}, {lost})")
    return losses, surviving


def gc_lines(rendered, surviving):
    lines = list(shares.load(rendered))
    clean = []
    for lang in "AB":
        group = [row for row in lines if row[0] == lang]
        for row, (raw, ok) in zip(group, surviving[lang], strict=True):
            if row[-1] != [tuple(w) for w in raw]:
                raise ValueError(f"T632 token stream differs in {lang}")
            if ok:
                clean.append(row)
    return lines, clean


def loss_table(losses):
    print("\n## GC losses before filtering\n")
    print("Question marks in the section column mean no Currier label. The first and rest columns "
          "give unreadable / all tokens in that position. Promoted counts retained lines with a lost opener.\n")
    print("| Section | Paragraph line | Lines | First | Rest | Dropped | Promoted |")
    print("|---|---|---:|---:|---:|---:|---:|")
    for (lang, role), c in sorted(losses.items()):
        print(f"| {lang} | {role} | {c['lines']} | {c['missing']}/{c['initial']} | "
              f"{c['lost']}/{c['rest']} | {c['dropped']} | {c['promoted']} |")


def compare(lines, reference, sensitivity=False):
    estimates = shares.expected(lines)
    for lang, role, _, _, words in lines:
        for group in ("All", "Paragraph " + role):
            estimates[lang, group, words[0][0]]["start"] += 1
    print("\n## " + ("Original first word readable" if sensitivity else "GC opening shares") + "\n")
    print("| Section | Lines | Initial | Open / total | GC share | Null share | z | ZL share | Change | Pass |")
    print("|---|---|---|---:|---:|---:|---:|---:|---:|---|")
    passed = defaultdict(list)
    for lang in "AB":
        groups = shares.TESTED if sensitivity else (*shares.TESTED, "Paragraph first")
        for group in groups:
            for g in shares.GLYPHS:
                key = lang, group, g
                c, ref = estimates[key], reference[key]
                k, n = c["start"], c["total"]
                a, b = Fraction(k, n), Fraction(ref["start"], ref["total"])
                delta = k - c["mu"]
                z = f"{float(delta)/sqrt(c['var']):+.2f}" if c["var"] else "—"
                diff, flag = "—", "—"
                if group in shares.TESTED:
                    change = a / b - 1
                    diff = f"{float(change):+.2%}"
                    flag = abs(change) <= Fraction(1, 5) and delta * (ref["start"] - ref["mu"]) > 0
                    passed[group, g].append(flag)
                print(f"| {lang} | {group} | {g} | {k}/{n} | {float(a):.3%} | "
                      f"{float(c['mu']/n):.3%} | {z} | {float(b):.3%} | {diff} | {flag} |")
    if not sensitivity:
        worst = min(sum(calls) for calls in passed.values())
        print("\n" + ["Not replicated.", "Partial.", "Replicated."][worst])


def secondary(path):
    rows, hdr = adjacent.lines_from(path), adjacent.headers(path)
    print("\n## T635 within paragraphs in GC, secondary\n")
    print("| Section | All | Unequal | Unequal MI | Null MI | MI z | Gallows pairs | Expected | O/E | Above 1.3 / 10 |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    pairs = {}
    for lg in "AB":
        ref = json.loads((adjacent.STORED / f"t586_{lg}.json").read_text())["F"]
        pairs[lg], _, _ = adjacent.measure(adjacent.original.D(lg, rows, hdr), ref, False)
    print("\n| Section | Above | Below | Observed | Expected | O/E | Reverse O/E |")
    print("|---|---|---|---:|---:|---:|---:|")
    for lg in "AB":
        for a, b, o, e, ratio, rev in pairs[lg]:
            print(f"| {lg} | {a} | {b} | {o} | {e:.3f} | {ratio:.3f} | {rev:.3f} |")


def main(repo, dl):
    shares.old.vx.setup(repo, dl)
    table = mapping.tables()["GC"]
    fixture(table)
    ref = controls(dl, repo, table)
    native = dl / "ivtff/GC2a-n.txt"
    losses, surviving = inspect_gc(native, table)
    with TemporaryDirectory(dir=RESULTS / "t637") as folder:
        path = Path(folder) / "GC-eva.txt"
        iv.render(native, table, path)
        lines, clean = gc_lines(path, surviving)
        loss_table(losses)
        compare(lines, ref)
        compare(clean, ref, True)
        secondary(path)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[4]))
