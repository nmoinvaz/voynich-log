"""T1036: recount T847 under the blind conventions, check it against T847's tables, run controls and a
convention sweep. Usage: t1036_compare.py DL WT OUTDIR. Standard library only."""
import csv
import os
import sys
from random import Random

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1036_recount as R  # noqa: E402

PUB = {  # published T847 cells: (parent, other) -> eligible, affected, slots, diff, starts
    ("T653", "IT2a"): (1221, 3, 9097, 14, 11),
    ("T653", "GC2a"): (1162, 6, 8592, 31, 25),
    ("T709", "IT2a"): (1251, 3, 9213, 14, 11),
    ("T709", "GC2a"): (1179, 6, 8609, 31, 25),
}
PUBCOV = {  # zl_only, other_only, both, stream
    ("T653", "IT2a"): (70, 7, 8, 570), ("T653", "GC2a"): (37, 160, 41, 476),
    ("T709", "IT2a"): (100, 8, 14, 587), ("T709", "GC2a"): (56, 189, 58, 478),
}
SIZES = {("T653", "A"): 808, ("T653", "B"): 1068, ("T709", "A"): 850, ("T709", "B"): 1110}


def kind_of(sa, sb):
    """same, shift or balanced by T722's rule: partition at shared cuts, unequal token counts imply balanced."""
    if sa == sb:
        return "same"
    cuts_a = {s for s, _ in sa} | {sa[-1][1]}
    cuts_b = {s for s, _ in sb} | {sb[-1][1]}
    shared = sorted(cuts_a & cuts_b)
    for lo, hi in zip(shared, shared[1:]):
        na = sum(1 for s, _ in sa if lo <= s < hi)
        nb = sum(1 for s, _ in sb if lo <= s < hi)
        if na != nb:
            return "balanced"
    return "shift"


def run(dl, wt, cv, want_detail=False):
    tab = R.load_gc_table(os.path.join(wt, "results", "t442", "t442b_tables.json"))
    zl, lang = R.read_words(os.path.join(dl, "ivtff", "ZL3b-n.txt"), "eva", cv)
    it, _ = R.read_words(os.path.join(dl, "ivtff", "IT2a-n.txt"), "eva", cv)
    gc, _ = R.read_words(os.path.join(dl, "ivtff", "GC2a-n.txt"), "gc", cv, tab)
    samples = R.build_samples(zl, it, gc, lang, cv)
    cells, detail = {}, []
    for name, keys in samples.items():
        for oname, other in (("IT2a", it), ("GC2a", gc)):
            r, cases = R.compare_pair(keys, zl, other, cv)
            cells[(name, oname)] = r
            if want_detail:
                detail.append((name, oname, keys, other))
    return zl, it, gc, lang, samples, cells, detail


def lines_detail(zl, samples, others, cv):
    """Per-line rows (sample, other, section, page, number, slots, kind, changed, starts) and offset rows."""
    lines, offs = {}, {}
    for name, keys in samples.items():
        for oname, other in others.items():
            for key, sec in keys:
                a, b = zl[key], other[key]
                n = len(a)
                ua, ub = None in a, None in b
                if ua or ub:
                    kind = "both_unreadable" if ua and ub else "left_unreadable" if ua else "right_unreadable"
                    lines[(name, oname, key)] = (sec, n, kind, 0, 0)
                    continue
                sa, ga = R.spans(a, cv)
                sb, gb = R.spans(b, cv)
                if ga != gb:
                    lines[(name, oname, key)] = (sec, n, "stream", 0, 0)
                    continue
                ch = [i for i in range(n) if sa[i] != sb[i]]
                kind = kind_of(sa, sb)
                starts = sum(1 for i in ch if sa[i][0] != sb[i][0])
                lines[(name, oname, key)] = (sec, n, kind, len(ch), starts)
                for i in ch:
                    offs[(name, oname, key, i + 1)] = (kind, sa[i][0], sa[i][1], sb[i][0], sb[i][1])
    return lines, offs


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.reader(fh))
    return rows[0], rows[1:]


def shift_cut(words, j, cv):
    """Move the last glyph of word j to the front of word j+1 (needs word j with 2+ glyphs)."""
    g = R.glyphs(words[j], cv)
    if len(g) < 2:
        return None
    out = list(words)
    out[j] = "".join(g[:-1])
    out[j + 1] = g[-1] + words[j + 1]
    return out


def main(dl, wt, out, second=None):
    R.lower_priority()
    cv = dict(R.DEFAULT)
    zl, it, gc, lang, samples, cells, _ = run(dl, wt, cv)
    others = {"IT2a": it, "GC2a": gc}
    checks = []  # (id, check, expected, observed, status, cases)

    def add(cid, text, exp, obs, cases=""):
        checks.append((cid, text, str(exp), str(obs), "pass" if exp == obs else "FAIL", cases))

    # 1 parent sizes
    for (name, sec), n in SIZES.items():
        add("C1", "%s section %s lines" % (name, sec), n, sum(1 for k, s in samples[name] if s == sec))
    # 2 parent list against T847 parents.csv
    _, prow = read_csv(os.path.join(wt, "results", "t847", "parents.csv"))
    ref = {(r[0], int(r[1])): (r[2], int(r[3]), int(r[4])) for r in prow}
    mine = {}
    for k, s in samples["T709"]:
        mine[k] = (s, len(zl[k]), 0)
    t653 = {k for k, _ in samples["T653"]}
    mine = {k: (v[0], v[1], int(k in t653)) for k, v in mine.items()}
    bad = ["results/t847/parents.csv:%d" % (i + 2) for i, r in enumerate(prow)
           if mine.get((r[0], int(r[1]))) != (r[2], int(r[3]), int(r[4]))]
    extra = [k for k in mine if k not in ref]
    add("C2", "parent lines, section, slots and T653 flag equal parents.csv", 0, len(bad) + len(extra),
        ";".join(bad[:20]))
    # 3 cells
    for key, pub in PUB.items():
        r = cells[key]
        obs = (r["eligible"], r["affected"], r["slots"], r["diff"], r["starts"])
        add("C3", "%s vs ZL/%s eligible, affected, slots, different spans, starts" % key, pub, obs)
    for key, pub in PUBCOV.items():
        r = cells[key]
        add("C3", "%s vs ZL/%s lost: ZL only, other only, both, stream" % key, pub,
            (r["zl_only"], r["other_only"], r["both"], r["stream"]))
    # 4 per-line, per-offset, coverage and groups against T847 tables
    lines, offs = lines_detail(zl, samples, others, cv)
    _, lrows = read_csv(os.path.join(wt, "results", "t847", "lines.csv"))
    refl = {}
    for i, r in enumerate(lrows):
        refl[(r[0], r[1], (r[3], int(r[4])))] = (r[2], int(r[5]), r[6], int(r[7]), int(r[8]), i + 2)
    bad = []
    for k, v in lines.items():
        rv = refl.get(k)
        if rv is None or rv[:5] != v:
            bad.append("results/t847/lines.csv:%d" % rv[5] if rv else "missing:%s.%d" % (k[2][0], k[2][1]))
    bad += ["results/t847/lines.csv:%d" % v[5] for k, v in refl.items() if k not in lines]
    add("C4", "every line row (section, slots, kind, changed, starts) equals lines.csv", 0, len(bad),
        ";".join(bad[:20]))
    _, orows = read_csv(os.path.join(wt, "results", "t847", "offsets.csv"))
    refo = {(r[0], r[1], (r[2], int(r[3])), int(r[5])): (r[4], int(r[6]), int(r[7]), int(r[8]), int(r[9]), i + 2)
            for i, r in enumerate(orows)}
    bad = []
    for k, v in offs.items():
        rv = refo.get(k)
        if rv is None or rv[:5] != v:
            bad.append("results/t847/offsets.csv:%d" % rv[5] if rv else "missing:%s.%d/%d" % (k[2][0], k[2][1], k[3]))
    bad += ["results/t847/offsets.csv:%d" % v[5] for k, v in refo.items() if k not in offs]
    add("C5", "every changed offset (kind, ZL and other start and end) equals offsets.csv", 0, len(bad),
        ";".join(bad[:20]))
    _, crow = read_csv(os.path.join(wt, "results", "t847", "coverage.csv"))
    mycov = {}
    for (name, oname, key), (sec, n, kind, ch, st) in lines.items():
        if kind in ("left_unreadable", "right_unreadable", "both_unreadable", "stream"):
            c = mycov.setdefault((name, oname, kind), [0, 0])
            c[0] += 1
            c[1] += n
    bad = ["results/t847/coverage.csv:%d" % (i + 2) for i, r in enumerate(crow)
           if mycov.get((r[0], r[1], r[2]), [0, 0]) != [int(r[3]), int(r[4])]]
    add("C6", "lost lines and lost slots by reason equal coverage.csv", 0, len(bad), ";".join(bad))
    _, grow = read_csv(os.path.join(wt, "results", "t847", "groups.csv"))
    mygrp = {}
    for (name, oname, key), (sec, n, kind, ch, st) in lines.items():
        if kind in ("same", "shift", "balanced"):
            c = mygrp.setdefault((name, oname, kind), [0, 0, 0, 0])
            c[0] += 1
            c[1] += n
            c[2] += ch
            c[3] += st
    bad = ["results/t847/groups.csv:%d" % (i + 2) for i, r in enumerate(grow)
           if mygrp.get((r[0], r[1], r[2]), [0, 0, 0, 0]) != [int(x) for x in r[3:7]]]
    add("C7", "same, shift and balanced groups equal groups.csv", 0, len(bad), ";".join(bad))
    nonbal = sum(1 for k, v in lines.items() if v[2] == "shift")
    add("C8", "affected lines that are pure cut shifts (T847 reports none)", 0, nonbal)

    # 5 controls
    for name, keys in samples.items():
        for oname, other in (("ZL", zl), ("IT2a", it), ("GC2a", gc)):
            r, cases = R.compare_pair(keys, other, other, cv)
            add("C9", "%s self-copy %s: different spans, starts" % (name, oname), (0, 0), (r["diff"], r["starts"]))
    for key, pub in PUB.items():
        name, oname = key
        keys = samples[name]
        r, _ = R.compare_pair(keys, others[oname], zl, cv)
        add("C10", "%s reversed (%s as left) different spans, starts, slots" % (name, oname),
            (pub[3], pub[4], pub[2]), (r["diff"], r["starts"], r["slots"]))
    # planted one-glyph cut moves on real lines of T709 against IT2a, clean lines with room
    keys = samples["T709"]
    clean = []
    for key, sec in keys:
        a, b = zl[key], it[key]
        if None in a or None in b:
            continue
        sa, ga = R.spans(a, cv)
        sb, gb = R.spans(b, cv)
        if ga == gb and sa == sb and any(len(R.glyphs(w, cv)) >= 2 for w in a[:-1]):
            clean.append(key)
    rnd = Random(1036)
    base, _ = R.compare_pair(keys, zl, it, cv)
    ok = True
    trial_rows = []
    for trial in range(1, 21):
        for k in (5, 6):
            pick = rnd.sample(clean, k)
            mod = dict(it)
            for key in pick:
                w = it[key]
                cand = [j for j in range(len(w) - 1) if len(R.glyphs(w[j], cv)) >= 2]
                mod[key] = shift_cut(w, rnd.choice(cand), cv)
            r, cases = R.compare_pair(keys, zl, mod, cv)
            good = (r["diff"] - base["diff"] == 2 * k and r["starts"] - base["starts"] == k
                    and r["affected"] - base["affected"] == k and r["eligible"] == base["eligible"])
            ok = ok and good
            trial_rows.append((trial, k, r["diff"] - base["diff"], r["starts"] - base["starts"], int(good)))
    add("C11", "40 plants of 5 or 6 one-glyph cut moves on real clean T709 lines give +2k spans, +k starts, +k lines",
        True, ok)
    # synthetic inventories as in the rule: 1000 slots, 5 vs 6 moved cuts
    ok2 = True
    rnd = Random(10361)
    for trial in range(20):
        for k in (5, 6):
            order = list(range(100))
            rnd.shuffle(order)
            moved = {x: rnd.randrange(9) for x in order[:k]}
            tot = 0
            for ln in range(100):
                a = ["aa"] * 10
                b = list(a)
                if ln in moved:
                    j = moved[ln]
                    b[j], b[j + 1] = "aaa", "a"
                sa, _ = R.spans(a, cv)
                sb, _ = R.spans(b, cv)
                tot += sum(1 for x, y in zip(sa, sb) if x != y)
            ok2 = ok2 and tot == 2 * k and ((tot * 100 > 1000) == (k == 6))
    add("C12", "20 synthetic inventories of 1,000 slots: 5 moves give 10 (not above 1%), 6 give 12 (above)", True, ok2)
    # toys
    toy = R.spans(["ckhy", "sh", "cth"], cv)
    add("C13", "toy compound units: spans and glyph tuple", ([(0, 2), (2, 3), (3, 4)], ("ckh", "y", "sh", "cth")), toy)
    add("C13", "toy compound cut inside a bench gallows changes the stream", True,
        R.spans(["ac", "hy"], cv)[1] != R.spans(["a", "chy"], cv)[1])
    sa, _ = R.spans(["aa", "b", "c"], cv)
    sb, _ = R.spans(["a", "a", "bc"], cv)
    add("C13", "toy split plus merge is balanced and all three slots differ", ("balanced", 3),
        (kind_of(sa, sb), sum(1 for x, y in zip(sa, sb) if x != y)))
    sa, _ = R.spans(["cha", "bb"], cv)
    sb, _ = R.spans(["ch", "abb"], cv)
    add("C13", "toy one-glyph cut shift is a shift with two slots different", ("shift", 2),
        (kind_of(sa, sb), sum(1 for x, y in zip(sa, sb) if x != y)))
    # decision rule
    flags = [r["diff"] * 100 > r["slots"] for r in cells.values()]
    small = min(r["slots"] for r in cells.values())
    add("C14", "no cell above 1% and every cell has 500 or more slots", (False, True),
        (any(flags), small >= 500))
    exact = all((cells[k]["slots"], cells[k]["diff"], cells[k]["affected"]) == (v[2], v[3], v[1])
                for k, v in PUB.items())
    add("C15", "slots, different spans and affected lines reproduce in all four cells", True, exact)

    # 6 convention sweep
    sweep = [
        ("break_gap", False, "<-> and <~> removed, words not split"),
        ("break_comma", False, "',' does not split words"),
        ("alt", "last", "[a:b] takes the last reading"),
        ("brace", "unreadable", "{xy} ligature word unreadable"),
        ("apos_unreadable", False, "apostrophe allowed in a word"),
        ("strip_h", False, "<@H=n> tags left in the text"),
        ("tok", r"ch|sh|[a-z]", "tokenizer without bench gallows"),
        ("tok", r"[a-z]", "tokenizer one glyph per letter"),
        ("need_open", False, "T653 without the readable-first-word rule"),
        ("ws", "drop", "whitespace inside a line dropped"),
    ]
    srows = []
    for key, val, label in sweep:
        c2 = dict(cv)
        c2[key] = val
        _, _, _, _, _, cc, _ = run(dl, wt, c2)
        srows.append((label, cc))
    with open(os.path.join(out, "sweep.csv"), "w", newline="\n") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["variant", "parent", "other", "parent_lines", "eligible", "affected", "slots", "diff", "starts",
                    "matches_published"])
        w.writerow(["blind default", "", "", "", "", "", "", "", "", "yes"])
        for label, cc in srows:
            for key in PUB:
                r = cc[key]
                pub = PUB[key]
                same = (r["eligible"], r["affected"], r["slots"], r["diff"], r["starts"]) == pub
                w.writerow([label, key[0], key[1], r["parent"], r["eligible"], r["affected"], r["slots"],
                            r["diff"], r["starts"], "yes" if same else "no"])
    with open(os.path.join(out, "cells.csv"), "w", newline="\n") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["parent", "other", "parent_lines", "zl_only", "other_only", "both", "stream", "eligible",
                    "affected", "slots", "diff", "diff_pct", "starts", "starts_pct"])
        for key, r in cells.items():
            w.writerow([key[0], key[1], r["parent"], r["zl_only"], r["other_only"], r["both"], r["stream"],
                        r["eligible"], r["affected"], r["slots"], r["diff"], "%.3f" % (100 * r["diff"] / r["slots"]),
                        r["starts"], "%.3f" % (100 * r["starts"] / r["slots"])])
    with open(os.path.join(out, "checks.csv"), "w", newline="\n") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["id", "check", "expected", "observed", "status", "failing_cases"])
        w.writerows(checks)
    with open(os.path.join(out, "affected.csv"), "w", newline="\n") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["parent", "other", "page", "line", "kind", "slot", "zl_start", "zl_end", "other_start", "other_end"])
        for (name, oname, key, slot), v in sorted(offs.items()):
            w.writerow([name, oname, key[0], key[1], v[0], slot, v[1], v[2], v[3], v[4]])
    fails = [c for c in checks if c[4] != "pass"]
    print("%d checks, %d fail" % (len(checks), len(fails)))
    for c in fails:
        print(c)
    print("supported" if not fails else "see failures")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
