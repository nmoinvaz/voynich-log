"""Align old word boundaries against shared ZL and GC gaps."""
import argparse
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
from random import Random

import numpy as np
import sys

ARGS = sys.argv[1:]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t742_pairs as early
import t744_shared as shared
import t745_gaps as pairs
import t749_odds as stats
from t735_lines import row, table, check, fmt, show
import t755_power as power

ROOT = Path(__file__).resolve().parents[1] / "results/t755"
READERS = ("FG2a", "CD2a")
SECTIONS = ("All", "A", "B", "Other")
GROUPS = ("Neither", "ZL", "GC", "Both")


def native(tokens, mapping, drawing):
    if drawing or not tokens:
        return None
    words = tuple(early.V.eva_word(t, mapping) for t in tokens)
    if not all(early.PLAIN.fullmatch(w) for w in words):
        return None
    chunks = [tuple(early.vx.glyphs(w)) for w in words]
    check(all("".join(g) == w for g, w in zip(chunks, words)), "native conversion loss")
    letters, cuts = shared.offsets.flatten(chunks)
    cuts -= {0, len(letters)}
    check(len(cuts) == len(words)-1, "cut inventory")
    return letters, cuts


def older(dl, name):
    filename, code = early.READINGS[name]
    path = dl / "ivtff" / filename
    mapping = early.table_json(dl)[code]
    raw = defaultdict(list)
    for r in early.V.read(path)[1]:
        if r["ltype"].startswith("P"):
            raw[r["page"], r["num"]].append(r)
    grouped = defaultdict(list)
    for r in early.read_records(path, code):
        grouped[r["page"], r["num"]].append(r)
    result = {}
    for key, rows in grouped.items():
        if len(rows) != 1 or len(raw[key]) != 1:
            continue
        r, loc = rows[0], raw[key][0]
        drawing = any(s in loc["raw"] for s in ("<->", "<~>"))
        seq = native(r["toks"], mapping, drawing)
        if seq:
            check(r["toks"] == early.M.units(code, loc["toks"]), "native reader disagreement")
        result[key] = seq
    return result


def modern(repo, dl):
    reader = shared.reader
    reader.lines.gc.shares.old.vx.setup(repo, dl)
    result = []
    for gc in (False, True):
        path = dl / "ivtff/GC2a-n.txt" if gc else repo / "voynich_20261028/data/ZL3b-n.txt"
        raw = reader.ref.stream(path, reader.lines.gc.mapping.tables()["GC"] if gc else None)
        drawings = {(r["page"], r["num"]) for r in reader.iv.read(path)[1]
                    if "<->" in r["raw"] or "<~>" in r["raw"]}
        result.append({key: (shared.parse(line, key in drawings), line[2]) for key, line in raw.items()})
    return result


def matches(a, b):
    return a is not None and b is not None and a[0] == b[0]


def boundaries(z, g):
    if not matches(z, g):
        return []
    letters, first = z
    second = g[1]
    output = []
    for pos in sorted(first.keys() & second.keys()):
        pair = 8*pairs.LX.get(letters[pos-1], 7) + pairs.RX.get(letters[pos], 7)
        mark = int(first[pos] == ",") + 2*int(second[pos] == ",")
        output.append((pos, pair, GROUPS[mark]))
    return output


def frame_for(lines, exposure="Both", gallows=False, observed=False):
    result = {}
    for key, gaps, cuts in lines:
        for pos, pair, group in gaps:
            if group not in (exposure, "Neither"):
                continue
            if gallows and pairs.labels(pair) != ("o", "gallows"):
                continue
            k = (key[0], pair)
            if observed:
                cell = result.setdefault(k, [0]*4)
                cell[2*int(group == "Neither")+int(pos in cuts)] += 1
            else:
                # Retain only the separate margins for each page and glyph class pair.
                margin = result.setdefault(k, [0]*3)
                margin[0] += 1
                margin[1] += group == exposure
                margin[2] += pos not in cuts
    return result


def fixture(fault):
    power.fixture(fault)
    raw = early.M.units("FG", [("O", "D", "Z"), ("M",)])
    mapping = {"O": "o", "DZ": "ckh", "M": "iin"}
    if fault == "unit":
        mapping.pop("DZ")
    mapped = native(raw, mapping, False)
    check(mapped == (("o", "ckh", "i", "i", "n"), {2}), "native compound units")
    check(native(raw, mapping, True) is None and native(raw+[("?",)], mapping, False) is None,
          "drawing and unknown")
    z = (tuple("okynqo"), {1: ",", 2: ",", 3: ".", 4: ".", 5: "."})
    g = (z[0], {1: ",", 2: ".", 3: ",", 4: "."})
    check(not boundaries(z, (z[0][1:], g[1])), "whole locus")
    if fault == "cut":
        g[1][2] = ","
    data = boundaries(z, g)
    check(data == [(1, 38, "Both"), (2, 63, "ZL"), (3, 7, "GC"), (4, 10, "Neither")],
          "shared mark groups")
    lines = [(("f", 1), data, {2, 4})]
    check(frame_for(lines) == {("f", 38): [1, 1, 1], ("f", 10): [1, 0, 0]}, "margin offsets")
    check(frame_for(lines, "ZL", observed=True) == {("f", 63): [0, 1, 0, 0], ("f", 10): [0, 0, 0, 1]},
          "single-reader outcomes")


def audit(repo, dl):
    digest = sha256((ROOT.parent / "t442/t442b_tables.json").read_bytes()).hexdigest()
    check(digest+"  t442b_tables.json" in (ROOT.parent / "t742/freeze.txt").read_text(), "mapping digest")
    zl, gc = modern(repo, dl)
    kept = {}
    exact = qualified = 0
    for key, (z, sec) in zl.items():
        g = gc.get(key, (None,))[0]
        exact += int(matches(z, g))
        common = boundaries(z, g)
        if common:
            kept[key] = common
            kinds = {kind for pos, pair, kind in common}
            qualified += "Both" in kinds or {"ZL", "GC"} <= kinds
    check((len(zl), exact, len(kept), qualified) == (4119, 1976, 1955, 227), "T744 inventory")
    print("# T755 · Alignment and synthetic power")
    print("\nT742 opener agreements and the T744 modern alignment matched their published counts.")
    table("Older alignments", "Reader Section ZL Unique Readable Exact Exact/ZL Exact/readable Triple Shared-lines Shared-gaps")
    records = {}
    for name, ref in zip(READERS, [(2362, 5, 2338), (1382, 5, 1344)]):
        opener = early.aligned(dl, name)
        check(tuple(opener[x] for x in ("aligned", "unmapped", "agree8")) == ref, "T742 opener counts")
        native_lines = older(dl, name)
        audit = defaultdict(Counter)
        records[name] = []
        for key, (z, sec) in zl.items():
            old = native_lines.get(key)
            matched = matches(z, old)
            triple = matched and matches(z, gc.get(key, (None,))[0])
            shared_line = triple and key in kept
            for section in ("All", sec if sec in ("A", "B") else "Other"):
                audit[section].update(total=1, unique=int(key in native_lines),
                                      readable=int(z is not None and old is not None), exact=int(matched),
                                      triple=int(triple), lines=int(shared_line),
                                      gaps=len(kept[key]) if shared_line else 0)
            if shared_line:
                records[name].append((key, kept[key], old[1]))
        for sec in SECTIONS:
            a = audit[sec]
            row(name, sec, a["total"], a["unique"], a["readable"], a["exact"],
                fmt(a["exact"]/a["total"]) if a["total"] else "—",
                fmt(a["exact"]/a["readable"]) if a["readable"] else "—",
                a["triple"], a["lines"], a["gaps"])
    return records


def support(frame):
    pages = {p for p, _ in frame}
    both = [k for k, (n, h, m) in frame.items() if 0 < h < n]
    info = [k for k in both if 0 < frame[k][2] < frame[k][0]]
    return len(pages), len(frame), len(both), len(info), len({p for p, _ in info})


def gate(repo, dl):
    lines = audit(repo, dl)
    table("Both versus neither margins", "Reader Gaps Both Neither Older-joins Pages Strata Both-groups Informative Info-pages")
    frames = {}
    for name, data in lines.items():
        frame = frame_for(data)
        frames[name] = frame
        n, h, m = (sum(v[i] for v in frame.values()) for i in range(3))
        row(name, n, h, n-h, m, *support(frame))
    table("Synthetic odds of two", "Reader Copy Planted-overlap Null-expected MH Low High Empty Detected")
    rng = Random(1755)
    hits = []
    for name, frame in frames.items():
        hit = 0
        for trial in range(20):
            planted = power.sample(frame, rng)
            null = stats.null_counts(planted)
            estimate = power.estimate(planted)
            detect = estimate[1] > 1
            hit += int(detect)
            row(name, trial+1, sum(v[0] for v in planted.values()), fmt(null), *show(estimate),
                "yes" if detect else "no")
        hits.append(hit)
    table("Power check", "Reader Detected Required Status")
    for name, total in zip(READERS, hits):
        row(name, total, 16, "pass" if total >= 16 else "fail")
    print("\nGate — " + ("untestable." if min(hits) < 16 else "passed."))
    return lines, hits


def separation(cells, ratio):
    # A draw has positive cross-product sum iff it includes a page contributing that direction.
    pages = {}
    forward = reverse = 0
    for (page, pair), (a, b, c, d) in cells.items():
        both = pages.setdefault(page, [False, False])
        both[0] |= bool(a*d)
        both[1] |= bool(b*c)
        forward += bool(a*d)
        reverse += bool(b*c)
    signs = np.asarray(list(pages.values()))[power.draws(len(pages))].any(axis=1)
    check((~signs.any(axis=1)).sum() == ratio[-1], "empty comparison")
    return forward, reverse, (signs[:, 0] & ~signs[:, 1]).sum()


def report(lines, hits):
    print("# T755 · Older joins at ZL and GC gaps")
    print("\nAll estimates are descriptive." if min(hits) < 16 else "\nThe pooled comparison decides.")
    table("Older joins", "Reader Marks Older-joins Marked Rate Control-joins Neither Control-rate MH Low High Empty")
    rows = []
    for label, exposure, gallows in [("Both", "Both", False), ("ZL-only", "ZL", False),
                                     ("GC-only", "GC", False), ("o-gallows", "Both", True)]:
        ratios = []
        for name, data in lines.items():
            cells = frame_for(data, exposure, gallows, True)
            margins = {k: stats.margins(v) for k, v in cells.items()}
            check(margins == {k: tuple(m) for k, m in frame_for(data, exposure, gallows).items()},
                  "observed margins")
            ratio = power.estimate(cells)
            ratios.append(ratio)
            raw = Counter((kind, offset in cuts) for _, common, cuts in data
                          for offset, pair, kind in common
                          if not gallows or (pairs.LEFT[pair//8], pairs.RIGHT[pair%8]) == ("o", "gallows"))
            direct = [raw[kind, cut] for kind in (exposure, "Neither") for cut in (False, True)]
            check([sum(c[i] for c in cells.values()) for i in range(4)] == direct, "group counts")
            row(name, label, *pairs.old.shares(cells.values())[:6], *show(ratio))
            rows.append((name, label, *support(margins), *separation(cells, ratio)))
        if label == "Both":
            verdict = power.call(hits, ratios)
    print(f"\nDecision — {verdict}.")
    table("Support", "Reader Marks Pages Strata Both-groups Informative Info-pages Positive-ad Positive-bc Infinite-draws")
    for record in rows:
        row(*record)
    print("\nZL-only and GC-only require one comma and one period. The reference is two periods.")
    print("The o-gallows rows compare both commas with two periods in that glyph pair alone.")
    print("Both-groups counts strata with both exposure groups. Informative requires both older outcomes too.")
    print("Positive-ad and Positive-bc count strata contributing to the MH numerator and denominator.")
    print("Empty counts undefined bootstrap draws. Positive over zero is infinite. Zero over zero is undefined.")


def main(args):
    fixture(args.mutate)
    if args.control:
        gate(args.repo, args.dl)
        return
    with redirect_stdout(StringIO()) as buf:
        lines, hits = gate(args.repo, args.dl)
    frozen = (ROOT / "gate.md").read_bytes()
    check(frozen == buf.getvalue().encode()+b"x"*int(args.mutate == "freeze"), "gate changed")
    report(lines, hits)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("repo", type=Path)
    parser.add_argument("bibles", type=Path)
    parser.add_argument("work", type=Path)
    parser.add_argument("dl", type=Path)
    parser.add_argument("--control", action="store_true")
    parser.add_argument("--mutate", choices=("plant", "page", "odds", "edge", "unit", "cut", "freeze"))
    main(parser.parse_args(ARGS))
