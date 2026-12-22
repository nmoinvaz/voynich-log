"""Check line-length contrasts on fully agreed transcription lines."""
import argparse
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from math import isclose
from pathlib import Path
from random import Random
from statistics import fmean, pstdev
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t653_agreement as agreement
import t667_length as prior
import t693_hands as hands
import t704_first as first
from t667_length import old, row, table
from t681_gaps import stream

ROOT = Path(__file__).resolve().parents[1] / "results"
POS = {"Main": -1, "First": 0, "Final": -1}
lines = old.lines


def check(ok, label):
    if not ok:
        raise ValueError(label)


def status(triple):
    if None in triple:
        return "Missing"
    if any(len(words) == 1 for words, marked in triple):
        return "Singleton"
    if any(not words or not all(words) for words, marked in triple):
        return "Unreadable"
    if any(marked for words, marked in triple):
        return "Uncertain"
    return "Clean" if len({words for words, marked in triple}) == 1 else "Different"


def sources(repo, dl):
    gc = agreement.gc
    gc.shares.old.vx.setup(repo, dl)
    data = repo / "voynich_20261028/data"
    mapping = gc.mapping.tables()["GC"]
    gc.fixture(mapping)
    readings, initials = [], []
    for path, convert in [(data / "ZL3b-n.txt", None), (data / "IT2a-n.txt", None),
                          (dl / "ivtff/GC2a-n.txt", mapping)]:
        raw = stream(path, convert)
        if not readings:
            raw_zl = raw
        _, loci = gc.iv.read(path)
        commas = {(r["page"], r["num"]) for r in loci if r["ltype"].startswith("P")
                  and "," in gc.iv.clean_text(r["raw"])}
        readings.append({k: (w, "," in s or k in commas) for k, (w, s, _) in raw.items()})
        _, starts = agreement.read(path, convert)
        check(starts == {k: tuple(agreement.opening(w) if w else None for w in ws)
                         for k, (ws, _, _) in raw.items()}, "original initials")
        initials.append(starts)
    labels = {k: status([reader.get(k) for reader in readings]) for k in readings[0]}
    for text, blocks in lines.voynich(repo, dl):
        if not text.startswith("ZL3b-"):
            break
        section = text[-1]
        zl = {k: words for k, (words, _, s) in raw_zl.items() if s == section}
        kept, _, lost = agreement.align({k: initials[0][k] for k in zl}, *initials[1:])
        counts = [lost[k] for k in ("lines", "missing", "length", "equal", "unreadable", "alone")]
        expected = "| " + " | ".join(map(str, [section, *counts, len(kept)])) + " |"
        check(expected in (ROOT / "t653/tables.md").read_text(), "alignment inventory")
        check(all(k in kept and all(kept[k].values()) for k in zl if labels[k] == "Clean"),
              "unanimity")
        yield section, blocks, zl, labels


def samples(blocks, zl):
    keys = iter(zl)
    result = {target: [] for target in POS}
    for page, block, vocab in blocks:
        flags = [lines.boundary(block, i, vocab) for i in range(len(block))]
        for i, (_, words) in enumerate(block):
            k = next(keys)
            check(k[0] == page and words == zl[k], "original locus")
            if flags[i][1]:
                words = words[1:]
            if not words or not words[-1]:
                continue
            final = i+1 == len(block) or flags[i+1][0]
            if not final and (flags[i+1][1] or not block[i+1][1] or not block[i+1][1][0]):
                continue
            sizes = tuple(len(lines.glyphs(w)) for w in words if w)
            if len(sizes) >= 4:
                result["Final" if final else "Main"].append((k, sizes))
                if not final and words[0]:
                    result["First"].append((k, sizes))
    check(next(keys, None) is None, "unused loci")
    main, final, _ = lines.collect(blocks, False)
    opening = first.adjust(list(first.annotate(blocks)), "i")[0]
    for name, ref in [("Main", main), ("Final", final), ("First", opening)]:
        check([(k[0], w) for k, w in result[name]] == [r[:2] for r in ref], "ordered "+name)
    return result


def baseline(sec, target, records, sd):
    pages = [k[0] for k, w in records]
    values = [old.d(w, sd, POS[target]) for k, w in records]
    a, lo, hi = old.page_ci(pages, values)
    check(f"| ZL3b-{sec} | {target} | {len(records)} | {a:+.5f} | {lo:+.5f} | {hi:+.5f} |"
          in first.REF.read_text().splitlines(), "full T667 sample")
    if target == "First":
        check(f"| ZL3b-{sec} | i | {len(set(pages))} | {len(records)} | 0 | {a:+.6f} | {lo:+.6f} | {hi:+.6f} |"
              in (ROOT / "t704/tables.md").read_text().splitlines(), "full T704 sample")
    check((lo <= 0 <= hi) == (sec == "A" and target == "Main"), "full decision")
    return a


class Pages:
    def __init__(self, pages):
        ids = {}
        self.group = [ids.setdefault(p, len(ids)) for p in pages]
        rng = Random(723)
        self.n = len(ids)
        self.take = np.array([rng.choices(range(self.n), k=self.n) for _ in range(2000)])
        self.counts = np.bincount(self.group)[self.take].sum(axis=1)

    def estimate(self, values):
        totals = np.bincount(self.group, weights=values)
        means = totals[self.take].sum(axis=1)/self.counts
        return fmean(values), *np.percentile(means, [2.5, 97.5])


def shifted(w, i, scale, delta):
    copy = list(w)
    copy[i] += scale*delta
    return old.d(copy, scale, i)


def detects(full, estimate):
    _, lo, hi = estimate
    return lo > 0 if full > 0 else hi < 0


def decision(pairs):
    if not pairs:
        return "untestable"
    if all(detects(full, ci) for full, ci in pairs):
        return "holds"
    if all(lo <= 0 <= hi and abs(value) < abs(full)/2 for full, (value, lo, hi) in pairs):
        return "fades"
    return "mixed"


def fixture(fault):
    agreement.fixture("")
    prior.fixtures(None)
    ok = (("cho", "dar"), False)
    check(status([(("cho",), False)]*3) == "Singleton", "unaligned singleton")
    check(status([ok]*3) == "Clean", "identical")
    for i in range(3):
        for different, category in [(None, "Missing"), ((("cho", None), False), "Unreadable"),
                                    ((("chod", "ar"), False), "Different"),
                                    ((("cho", "dor"), False), "Different"),
                                    ((ok[0], fault != "comma"), "Uncertain")]:
            trial = [ok]*3
            trial[i] = different
            check(status(trial) == category, "agreement "+category)
    pg = Pages("abbc")
    values = [1, 3, 5, 8]
    manual = [fmean(values[j] for p in draw for j, x in enumerate(pg.group) if p == x)
              for draw in pg.take]
    if fault == "page":
        pg.counts[0:] = 4
    check(np.allclose(pg.estimate(values), (4.25, *np.percentile(manual, [2.5, 97.5]))), "page draws")
    for i, delta in [(0, .2), (-1, -.12)]:
        w = [3, 2, 5, 4]
        check(isclose(shifted(w, i, 2, -delta if fault == "sign" else delta)-old.d(w, 2, i), delta),
              "planted sign")
    check(not hands.enough(15) and hands.enough(16), "gate cutoff")
    hit, fade, tie = (1, (.6, .2, .8)), (-1, (-.1, -.2, 0)), (1, (.5, 0, .7))
    check([decision(x) for x in ([], [hit], [fade], [hit, fade], [fade if fault == "tie" else tie])]
          == ["untestable", "holds", "fades", "mixed", "mixed"], "decision rule")


def gate(records, index, sd, delta):
    if not records:
        return 0, 0, 0, []
    bootstrap = Pages([k[0] for k, w in records])
    rows = [sorted(w) for k, w in records]
    sigma = prior.exact(rows, sd, None)
    rng = Random(663)
    false, results = 0, []
    for _ in range(20):
        shuffled = [w.copy() for w in rows]
        for w in shuffled:
            rng.shuffle(w)
        before = bootstrap.estimate([old.d(w, sd, index) for w in shuffled])
        after = bootstrap.estimate([shifted(w, index, sd, delta) for w in shuffled])
        check(np.allclose(np.subtract(after, before), delta, rtol=0, atol=1e-12), "plant magnitude")
        false += detects(delta, before)
        results.append(detects(delta, after))
    return bootstrap.n, sigma, false, results


def screen(repo, dl):
    prepared = {}
    print("# T723 · Selection and planted shifts")
    print("\nExclusions are disjoint, in column order. All counts precede any clean D.")
    table("ZL inventory", "Section Target Total Missing Singleton Unreadable Uncertain Different Clean Fraction")
    for sec, blocks, zl, labels in sources(repo, dl):
        data = samples(blocks, zl)
        sd = pstdev(x for _, w in data["Main"] for x in w)
        for target, keys in [("All", list(zl))] + [(t, [k for k, _ in records]) for t, records in data.items()]:
            c = Counter(labels[k] for k in keys)
            row(sec, target, len(keys), *(c[s] for s in ("Missing", "Singleton", "Unreadable", "Uncertain", "Different", "Clean")),
                f"{c['Clean']/len(keys):.2%}")
        for target, records in data.items():
            full = baseline(sec, target, records, sd)
            clean = [r for r in records if labels[r[0]] == "Clean"]
            rest = [r for r in records if labels[r[0]] != "Clean"]
            prepared[sec, target] = (sd, full, clean, rest)
    check(len(prepared) == 6, "section inventory")
    table("Half-size shifts", "Section Target SD Full-D Shift Clean Pages Null-SD Unplanted Trials Hits Gate")
    tests = {}
    for (sec, target), (sd, full, clean, _) in prepared.items():
        n, sigma, false, hits = gate(clean, POS[target], sd, full/2)
        tests[sec, target] = hands.enough(sum(hits))
        row(sec, target, f"{sd:.6f}", f"{full:+.7f}", f"{full/2:+.7f}", len(clean), n,
            f"{sigma:.7f}" if clean else "—", false, len(hits), sum(hits),
            "testable" if tests[sec, target] else "untestable")
    return prepared, tests


def report(prepared, tests):
    print("# T723 · Full and selected line contrasts")
    print("\nClean and complement intervals use Random(723). Only eligible clean rows decide.")
    selected = {t: [] for t in POS}
    table("Estimates", "Section Target Sample Lines Pages Full-D D Low High Role")
    for key, (sd, full, clean, rest) in prepared.items():
        sec, target = key
        deciding = tests[key] and key != ("A", "Main")
        total = 0.
        for name, records in [("Clean", clean), ("Complement", rest)]:
            if not records:
                row(sec, target, name, 0, 0, f"{full:+.6f}", "—", "—", "—", "empty")
                continue
            pages = Pages([k[0] for k, _ in records])
            ci = pages.estimate([old.d(w, sd, POS[target]) for k, w in records])
            total += ci[0]*len(records)
            use = deciding and name == "Clean"
            if use:
                selected[target].append((full, ci))
            row(sec, target, name, len(records), pages.n, f"{full:+.6f}", *(f"{x:+.6f}" for x in ci),
                "deciding" if use else "descriptive")
        check(isclose(total/(len(clean)+len(rest)), full, abs_tol=1e-12), "weighted reconstruction")
    table("Decision", "Target Eligible-sections Result")
    for target, pairs in selected.items():
        row(target, len(pairs), decision(pairs))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["fixture", "gate", "score"])
    parser.add_argument("--mutate", choices=["comma", "sign", "page", "tie", "gate"])
    args = parser.parse_args(sys.argv[5:])
    fixture(args.mutate)
    if args.mode == "fixture":
        sys.exit(0)
    with redirect_stdout(StringIO()) as log:
        samples_by_cell, passed = screen(Path(sys.argv[1]), Path(sys.argv[4]))
    if args.mode == "gate":
        print(log.getvalue(), end="")
    else:
        frozen = (ROOT / "t723/gate.md").read_bytes()
        check(log.getvalue().encode() == (frozen[1:] if args.mutate == "gate" else frozen), "gate changed")
        report(samples_by_cell, passed)
