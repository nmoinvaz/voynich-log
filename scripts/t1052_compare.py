"""T1052: compare the recount with T824's published numbers, run toggles and negative controls.

Usage: python3 -I -B scripts/t1052_compare.py DL OUTDIR
Writes checks.csv, unstated.csv, cases.csv, controls.csv, counts.csv and keys_*.csv into OUTDIR.
"""
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1052_recount as R  # noqa: E402

PUBLISHED = [
    # (check, reading, cell, metric, published)
    ("T790 pages", "ZL3b", "A", "pages", 114), ("T790 pages", "ZL3b", "B", "pages", 59),
    ("T790 pages", "IT2a", "A", "pages", 114), ("T790 pages", "IT2a", "B", "pages", 59),
    ("T790 words", "ZL3b", "A", "words", 11194), ("T790 words", "ZL3b", "B", "words", 12176),
    ("T790 words", "IT2a", "A", "words", 11081), ("T790 words", "IT2a", "B", "words", 12124),
    ("T790 slots", "ZL3b", "A", "slots", 8087), ("T790 slots", "ZL3b", "B", "slots", 9425),
    ("T790 slots", "IT2a", "A", "slots", 7974), ("T790 slots", "IT2a", "B", "slots", 9373),
    ("X", "ZL3b", "B", "X", 120), ("X", "IT2a", "B", "X", 112),
    ("X", "ZL3b", "A", "X", 48), ("X", "IT2a", "A", "X", 40),
    ("strings repeating in both", "both", "B", "strings", 40),
    ("common copies by string", "both", "B", "copies", 90),
    ("same key", "both", "B", "same_key", 89),
    ("same key and shared partner", "both", "B", "partner", 89),
    ("strings repeating in both", "both", "A", "strings", 17),
    ("common copies by string", "both", "A", "copies", 34),
    ("same key", "both", "A", "same_key", 34),
    ("same key and shared partner", "both", "A", "partner", 34),
    ("beside: distinct repeated strings", "ZL3b", "B", "distinct", 54),
    ("beside: distinct repeated strings", "IT2a", "B", "distinct", 50),
    ("beside: distinct repeated strings", "ZL3b", "A", "distinct", 24),
    ("beside: distinct repeated strings", "IT2a", "A", "distinct", 20),
    ("beside: occurrences of shared strings", "ZL3b", "B", "occ_ZL3b", 92),
    ("beside: occurrences of shared strings", "IT2a", "B", "occ_IT2a", 92),
    ("beside: occurrences of shared strings", "ZL3b", "A", "occ_ZL3b", 34),
    ("beside: occurrences of shared strings", "IT2a", "A", "occ_IT2a", 34),
]
WITHIN = {("ZL3b", "A"): 1, ("ZL3b", "B"): 9, ("IT2a", "A"): 1, ("IT2a", "B"): 8}
FILES = {"ZL3b": "dl/ivtff/ZL3b-n.txt", "IT2a": "dl/ivtff/IT2a-n.txt"}


def metric(res, reading, cell, name):
    if reading == "both":
        return res[cell][name]
    if name.startswith("occ_"):
        return res[cell][name]
    return res[reading]["cells"][cell][name]


def within(res, reading, cell):
    pc = Counter()
    for p, loc, t, ln in all_slots(res, reading, cell):
        pc[(p, t)] += 1
    return sum(n - 1 for n in pc.values())


_SLOTS = {}


def all_slots(res, reading, cell):
    return _SLOTS[(id(res), reading, cell)]


def collect(dl, tog):
    res = R.analyze(dl, tog)
    t = dict(R.DEFAULTS, **(tog or {}))
    for reading, fname in R.READINGS:
        pages, order, _ = R.parse(os.path.join(dl, "ivtff", fname), t)
        sel = R.select(pages, order, t)
        for cell in R.CELLS:
            slots, _ = R.slots_of(pages, sel[cell], t)
            _SLOTS[(id(res), reading, cell)] = slots
            res[reading]["cells"][cell]["locs"] = {
                (R.pid(n, t), loc) for n in sel[cell] for loc, _, ws in pages[n]["lines"]}
    return res


def headline(res):
    out = {}
    for reading in ("ZL3b", "IT2a"):
        for cell in R.CELLS:
            out["%s_%s_words" % (reading, cell)] = res[reading]["cells"][cell]["words"]
            out["%s_%s_slots" % (reading, cell)] = res[reading]["cells"][cell]["slots"]
            out["%s_%s_X" % (reading, cell)] = res[reading]["cells"][cell]["X"]
    for cell in R.CELLS:
        for m in ("strings", "copies", "same_key", "partner"):
            out["%s_%s" % (cell, m)] = res[cell][m]
    return out


def main(dl, out):
    R.set_priority()
    os.makedirs(out, exist_ok=True)
    res = collect(dl, {})
    R.write(res, out)

    # 1. published numbers
    rows = [("check", "reading", "cell", "metric", "published", "recount", "status")]
    ok = True
    for chk, reading, cell, m, pub in PUBLISHED:
        v = metric(res, reading, cell, m)
        status = "pass" if v == pub else "FAIL"
        beside = chk.startswith("beside")
        ok &= (status == "pass") or beside
        rows.append((chk, reading, cell, m, pub, v, status))
    for (reading, cell), pub in sorted(WITHIN.items()):
        v = within(res, reading, cell)
        rows.append(("beside: T790 repeats within a page", reading, cell, "within", pub, v,
                     "pass" if v == pub else "FAIL"))
    for cell in R.CELLS:
        for reading in ("ZL3b", "IT2a"):
            x = res[reading]["cells"][cell]["X"]
            share = 100.0 * res[cell]["partner"] / x
            pub = {("ZL3b", "B"): "74.2", ("IT2a", "B"): "79.5",
                   ("ZL3b", "A"): "70.8", ("IT2a", "A"): "85.0"}[(reading, cell)]
            rows.append(("share of X (%)", reading, cell, "share", pub, "%.1f" % share,
                         "pass" if "%.1f" % share == pub else "FAIL"))
    # missing loci and duplicate keys
    for cell in R.CELLS:
        zl = res["ZL3b"]["cells"][cell]["locs"]
        it = res["IT2a"]["cells"][cell]["locs"]
        miss = 0
        for reading, other in (("ZL3b", it), ("IT2a", zl)):
            for p, loc, t, ln in res[reading]["cells"][cell]["rep"]:
                if (p, loc) not in other:
                    miss += 1
        rows.append(("beside: repeated slots whose P locus is absent from the other reading",
                     "both", cell, "missing", 0, miss, "pass" if miss == 0 else "FAIL"))
        dups = res[cell]["dup_keys"]
        rows.append(("beside: duplicate shared keys", "both", cell, "dup_keys",
                     1 if cell == "B" else 0, len(dups),
                     "pass" if len(dups) == (1 if cell == "B" else 0) else "FAIL"))
    pub_dup = [k for k in res["B"]["dup_keys"]]
    rows.append(("beside: duplicate key page and locus", "both", "B", "dup_page_locus",
                 "f75r.13", ";".join("%s.%d" % (p, loc) for p, loc, t in pub_dup),
                 "pass" if [(p, loc) for p, loc, t in pub_dup] == [("f75r", 13)] else "FAIL"))
    with open(os.path.join(out, "checks.csv"), "w", newline="\n", encoding="utf-8") as fh:
        for r in rows:
            fh.write(",".join('"%s"' % str(x) if "," in str(x) else str(x) for x in r) + "\n")

    # 2. cases: every repeated slot not kept as shared with a partner, file:line
    kept = {}
    for cell in R.CELLS:
        common = res[cell]["common"]
        pages_of = defaultdict(set)
        for (p, loc, t), n in common.items():
            pages_of[t].add(p)
        kept[cell] = {k for k in common if len(pages_of[k[2]]) >= 2}
    with open(os.path.join(out, "cases.csv"), "w", newline="\n", encoding="utf-8") as fh:
        fh.write("cell,reading,file_line,page,locus,triple,why\n")
        for cell in R.CELLS:
            for reading in ("ZL3b", "IT2a"):
                seen = Counter()
                other = "IT2a" if reading == "ZL3b" else "ZL3b"
                other_keys = Counter((p, loc, t) for p, loc, t, _ in res[other]["cells"][cell]["rep"])
                for p, loc, t, ln in sorted(res[reading]["cells"][cell]["rep"],
                                            key=lambda s: (s[3], s[2])):
                    k = (p, loc, t)
                    seen[k] += 1
                    if k in kept[cell] and seen[k] <= min(
                            Counter((a, b, c) for a, b, c, _ in res[reading]["cells"][cell]["rep"])[k],
                            other_keys[k]):
                        continue
                    why = "not repeated at this key in " + other if other_keys[k] == 0 else \
                        "extra copy beyond the other reading's multiplicity"
                    fh.write("%s,%s,%s:%d,%s,%d,%s,%s\n" % (
                        cell, reading, FILES[reading], ln, p, loc, " ".join(t), why))

    # 3. toggles
    base = headline(res)
    keys = sorted(base)
    toggles = [
        ("tilde", "split", "<~> splits words (blind default)"),
        ("codes", "split", "@NNN; splits a chunk (blind default)"),
        ("codes", "join", "@NNN; removed, letters joined"),
        ("apos", "split", "' splits a chunk (blind default)"),
        ("apos", "join", "' removed, letters joined"),
        ("brace", "drop", "{...} content removed"),
        ("brace", "dropchunk", "chunk with braces dropped"),
        ("qmark", "split", "chunk with ? tokenized, not dropped"),
        ("qmark", "barrier", "chunk with ? kept as a barrier"),
        ("bracket", "1", "second reading of [a:b]"),
        ("gap", "join", "<-> joins words"),
        ("page", "base", "f67r1 and f67r2 one page"),
        ("ros", "on", "fRos-style pages allowed"),
        ("minwords", "30", "page needs 30 words"),
        ("minwords", "50", "page needs 50 words"),
        ("ros", "on+minwords=30", "fRos-style pages allowed with a 30-word floor"),
        ("rawq", "1", "? test before [a:b] resolution"),
        ("rawc", "1", "@ test before [a:b] resolution"),
        ("rawa", "1", "' test before [a:b] resolution"),
    ]
    with open(os.path.join(out, "unstated.csv"), "w", newline="\n", encoding="utf-8") as fh:
        fh.write("toggle,value,meaning," + ",".join(keys) + "\n")
        fh.write("final,-,adopted conventions," + ",".join(str(base[k]) for k in keys) + "\n")
        for name, val, meaning in toggles:
            tg = {name: val}
            if "+" in val:
                v0, rest = val.split("+")
                k2, v2 = rest.split("=")
                tg = {name: v0, k2: v2}
            h = headline(collect(dl, tg))
            fh.write('%s,%s,"%s",%s\n' % (name, val, meaning, ",".join(
                str(h[k]) if h[k] == base[k] else "%d(%+d)" % (h[k], h[k] - base[k]) for k in keys)))
        h = headline(collect(dl, {"tilde": "split", "codes": "split", "apos": "split"}))
        fh.write('blind,-,"blind defaults all together",%s\n' % ",".join(
            str(h[k]) if h[k] == base[k] else "%d(%+d)" % (h[k], h[k] - base[k]) for k in keys))

    # 4. negative controls
    ctl = [("control", "expected", "got", "status")]
    for reading in ("ZL3b", "IT2a"):
        for cell in R.CELLS:
            rep = res[reading]["cells"][cell]["rep"]
            sh = R.shared(rep, rep)
            x = res[reading]["cells"][cell]["X"]
            ctl.append(("self-match %s %s partner == X" % (reading, cell), x, sh["partner"],
                        "pass" if sh["partner"] == x else "FAIL"))
    for cell in R.CELLS:
        zl = res["ZL3b"]["cells"][cell]["rep"]
        it = list(res["IT2a"]["cells"][cell]["rep"])
        base_sh = res[cell]
        victim = sorted(k for k in kept[cell])[0]
        idx = next(i for i, s in enumerate(it) if (s[0], s[1], s[2]) == victim)
        moved = list(it)
        moved[idx] = (victim[0], victim[1] + 1000, victim[2], moved[idx][3])
        sh = R.shared(zl, moved)
        ctl.append(("relocate one IT2a key %s: same_key falls by 1" % cell, base_sh["same_key"] - 1,
                    sh["same_key"], "pass" if sh["same_key"] == base_sh["same_key"] - 1 else "FAIL"))
        ctl.append(("relocate one IT2a key %s: string copies unchanged" % cell, base_sh["copies"],
                    sh["copies"], "pass" if sh["copies"] == base_sh["copies"] else "FAIL"))
        dropped = it[:idx] + it[idx + 1:]
        sh = R.shared(zl, dropped)
        ctl.append(("drop one common IT2a slot %s: copies fall by 1" % cell, base_sh["copies"] - 1,
                    sh["copies"], "pass" if sh["copies"] == base_sh["copies"] - 1 else "FAIL"))
    ctl.append(("string-only matcher B gives more than the keyed matcher",
                "%d>%d" % (res["B"]["copies"], res["B"]["same_key"]),
                "%d>%d" % (res["B"]["copies"], res["B"]["same_key"]),
                "pass" if res["B"]["copies"] > res["B"]["same_key"] else "FAIL"))
    # hand-counted synthetic
    t1, t2 = ("a", "b", "c"), ("d", "e", "f")
    zl = [("p1", 5, t1, 1), ("p2", 6, t1, 2), ("p1", 7, t2, 3), ("p3", 8, t2, 4), ("p3", 9, t2, 5)]
    it = [("p1", 5, t1, 1), ("p3", 9, t1, 2), ("p1", 7, t2, 3), ("p3", 8, t2, 4)]
    sh = R.shared(zl, it)
    # strings: t1 min(2,2)=2 and t2 min(3,2)=2 -> copies 4; keys: (p1,5,t1),(p1,7,t2),(p3,8,t2) -> 3;
    # partner: t1 has only p1 common -> dropped; t2 has p1,p3 -> kept 2
    for name, exp, got in (("synthetic strings", 2, sh["strings"]), ("synthetic copies", 4, sh["copies"]),
                           ("synthetic same_key", 3, sh["same_key"]), ("synthetic partner", 2, sh["partner"])):
        ctl.append((name, exp, got, "pass" if exp == got else "FAIL"))
    zl2 = [("p1", 5, t1, 1), ("p1", 5, t1, 1), ("p2", 6, t1, 2)]
    it2 = [("p1", 5, t1, 1), ("p2", 6, t1, 2), ("p2", 6, t1, 2)]
    sh = R.shared(zl2, it2)
    ctl.append(("synthetic multiplicity: min per key, same_key", 2, sh["same_key"],
                "pass" if sh["same_key"] == 2 else "FAIL"))
    with open(os.path.join(out, "controls.csv"), "w", newline="\n", encoding="utf-8") as fh:
        for r in ctl:
            fh.write(",".join('"%s"' % str(x) if "," in str(x) or ":" in str(x) else str(x) for x in r) + "\n")

    fails = [r for r in rows[1:] if r[-1] == "FAIL"] + [r for r in ctl[1:] if r[-1] == "FAIL"]
    print("verdict-bearing checks pass:", ok, " failures:", len(fails))
    for r in fails:
        print("FAIL", r)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
