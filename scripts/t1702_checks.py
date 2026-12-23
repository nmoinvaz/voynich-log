"""Compare every T1688 number with the recount, under T1688's conventions where the rule is silent.
Usage: t1702_checks.py DL"""
import csv
import json
import math
import random
import subprocess
import sys
import importlib.util
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("recount", HERE / "t1702_recount.py")
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)
OUT = HERE.parent / "results/t1702"
TARGET = "fe990ca9"
NAMES = {"all": "all", "e": "pair e", "i": "pair i", "A": "language A", "B": "language B",
         "eA": "pair e language A", "eB": "pair e language B",
         "iA": "pair i language A", "iB": "pair i language B"}
VARIANTS = {"both": ("prev", "next"), "previous only": ("prev",), "next only": ("next",)}
rows = []


def theirs(kind, name):
    return json.loads(subprocess.check_output(
        ["git", "-C", str(HERE), "show", f"{TARGET}:results/t1688/{kind}_{name}.json"]))


def check(where, target, own):
    if isinstance(target, float) or isinstance(own, float):
        ok = math.isclose(target, own, rel_tol=1e-9, abs_tol=1e-9)
    else:
        ok = target == own
    rows.append([where, "no", target, own, "1e-9" if isinstance(target, float) else "exact",
                 "yes" if ok else "no"])


def quantile(values, q):
    return values[math.ceil(len(values) * q / 100) - 1]


def plant(toks, strata, labels, pages, rng):
    """The recount's plant with every page of the file drawing its sign by rng.choice, in file order."""
    sign = {p: rng.choice((-1, 1)) for p in pages}
    out = labels[:]
    for members in strata:
        big, k = len(members), sum(labels[i] for i in members)
        if k in (0, big):
            continue
        odds = k / (big - k)
        probs = []
        for i in members:
            w = odds * math.exp(0.6 * sign[toks[i]["page"]])
            probs.append(w / (1 + w))
        while True:
            draw = [1 if rng.random() < p else 0 for p in probs]
            if sum(draw) == k:
                break
        for i, a in zip(members, draw):
            out[i] = a
    return out


def null_of(design, group, labels, extra=None):
    values = {g: [] for g, xs in group.items() if xs}
    other = {g: [] for g in values}
    for o in r.permutations(design, labels, random.Random(1688), r.PERMS):
        for store, d in ((values, design), (other, extra)):
            if d is None:
                continue
            z = d.z2(o)
            for g in store:
                store[g].append(math.fsum(z[x] for x in group[g]) / len(group[g]))
    for store in (values, other):
        for vals in store.values():
            vals.sort()
    return values, other


def mean_z2(design, group, o):
    z = design.z2(o)
    return {g: math.fsum(z[x] for x in xs) / len(xs) for g, xs in group.items() if xs}


def judge(where, target, observed, null):
    hits = sum(v >= observed - 1e-9 for v in null)
    for key, own in (("observed", observed), ("hits", hits), ("p", (1 + hits) / (1 + len(null))),
                     ("null_median", quantile(null, 50)), ("null_q99", quantile(null, 99)),
                     ("null_max", null[-1])):
        check(f"{where}.{key}", target[key], own)


def one(dl, name):
    lines = r.load(Path(dl) / "ivtff" / f"{name}-n.txt")
    pages = []
    for row in (Path(dl) / "ivtff" / f"{name}-n.txt").read_text(encoding="latin-1").splitlines():
        m = r.LOCUS.match(row)
        if m and m.group(1) not in pages:
            pages.append(m.group(1))
    cls = r.classes(lines)
    table = r.twins()
    toks, dropped = r.tokens(lines, table, cls)
    labels = [t["a"] for t in toks]
    score, cells = theirs("score", name), theirs("cells", name)

    for side, key in (("previous", "prev"), ("next", "next")):
        t = cells["neighbor_classes"][side]
        check(f"{name} classes.{side}", " ".join(t["classes"]), " ".join([*cls[key]["top"], "other"]))
        types = Counter(r.GLYPH.findall(w)[-1 if key == "prev" else 0]
                        for w in {raw[j] for _, _, raw, kept in lines for j in kept})
        for glyph in sorted(set(types) | set(t["word_types"])):
            check(f"{name} word_types.{side}.{glyph}", t["word_types"].get(glyph, 0), types[glyph])
        seen = Counter()
        for _, _, raw, kept in lines:
            for i in range(1, len(kept) - 1):
                if raw[kept[i]] in table:
                    word = raw[kept[i] + (-1 if key == "prev" else 1)]
                    gone = "?" in word or "!" in word
                    seen["dropped" if gone else r.GLYPH.findall(word)[-1 if key == "prev" else 0]] += 1
        for glyph in sorted(set(seen) | set(t["tokens_by_glyph"])):
            check(f"{name} tokens_by_glyph.{side}.{glyph}", t["tokens_by_glyph"].get(glyph, 0), seen[glyph])
    mid = Counter(raw[j] for _, _, raw, kept in lines for j in kept[1:-1])
    for kind in "ei":
        for long, short, a, b in cells["twins"][kind]:
            check(f"{name} twin.{long}", a, mid[long])
            check(f"{name} twin.{short}", b, mid[short])
    check(f"{name} mid_line_twin_tokens", cells["mid_line_twin_tokens"], len(toks))

    for variant, keys in VARIANTS.items():
        strata = r.strata_of(toks, keys)
        keyed = r.Design(toks, strata, labels)
        keep = sorted(i for m in strata if len(m) >= 2 for i in m)
        sub = [toks[i] for i in keep]
        sub_labels = [t["a"] for t in sub]
        plain_strata = r.strata_of(sub, ())
        plain = r.Design(sub, plain_strata, sub_labels, cells=keyed.cells)
        group = r.groups(toks, keyed.cells)
        where = {i: x for x, i in enumerate(keep)}
        keyed_sub = r.Design(sub, [[where[i] for i in m] for m in strata if len(m) >= 2], sub_labels,
                             cells=keyed.cells)
        null, _ = null_of(keyed, group, labels)
        null_plain, _ = null_of(plain, group, sub_labels)
        obs, obs_plain = mean_z2(keyed, group, keyed.o), mean_z2(plain, group, plain.o)
        t = score["shape"][variant]
        for key, own in (("tokens_in_shared_strata", len(sub)), ("cells", len(keyed.cells)),
                         ("V_sum", keyed.vsum), ("V_sum_without_keys", plain.vsum)):
            check(f"{name} shape.{variant}.{key}", t[key], own)
        for g in obs:
            t = score["variants"][variant][NAMES[g]]
            base = f"{name} {variant}.{NAMES[g]}"
            x, x0 = obs[g] - 1, obs_plain[g] - 1
            check(f"{base}.cells", t["cells"], len(group[g]))
            check(f"{base}.x", t["excess"], x)
            check(f"{base}.x0", t["excess_without"], x0)
            check(f"{base}.ratio", t["ratio"], x / x0)
            judge(f"{base}.with_keys", t["with_keys"], obs[g], null[g])
            judge(f"{base}.without_keys", t["without_keys"], obs_plain[g], null_plain[g])
        if variant != "both":
            continue
        z = {(c["page"], c["pair"]): (c["z"], c["z_without_keys"]) for c in score["cells"]}
        check(f"{name} z.cells", len(z), len(keyed.cells))
        for n, c in enumerate(keyed.cells):
            check(f"{name} z.{c[0]}.{c[1]}", z[c][0], (keyed.o[n] - keyed.e[n]) / math.sqrt(keyed.v[n]))
            check(f"{name} z_plain.{c[0]}.{c[1]}", z[c][1],
                  (plain.o[n] - plain.e[n]) / math.sqrt(plain.v[n]))
        per_cell = {(c["page"], c["pair"]): c for c in cells["cells"]}
        size = Counter((t["page"], t["kind"]) for t in sub)
        for n, c in enumerate(keyed.cells):
            check(f"{name} V.{c[0]}.{c[1]}", per_cell[c]["V"], keyed.v[n])
            check(f"{name} V_plain.{c[0]}.{c[1]}", cells["V_without_keys"][cells["cells"].index(per_cell[c])],
                  plain.v[n])
            check(f"{name} tokens.{c[0]}.{c[1]}", per_cell[c]["tokens"], size[c])
        _, alone = null_of(keyed_sub, group, sub_labels, extra=plain)
        for g, vals in alone.items():
            t = score["neighbors_alone"][NAMES[g]]
            check(f"{name} alone.{NAMES[g]}.mean", t["mean"], math.fsum(vals) / len(vals))
            check(f"{name} alone.{NAMES[g]}.q99", t["q99"], quantile(vals, 99))
            check(f"{name} alone.{NAMES[g]}.max", t["max"], vals[-1])

        q99 = quantile(null["all"], 99)
        forecast, control, arm = (theirs(k, name) for k in ("forecast", "control", "null_arm"))
        counts = {}
        for label, seed, count in (("forecast", 16881, 1000), ("control", 16882, 20)):
            rng = random.Random(seed)
            values = [keyed.stat(keyed.observed(plant(toks, strata, labels, pages, rng)))
                      for _ in range(count)]
            counts[label] = sum(v > q99 for v in values), sorted(values)
        above, values = counts["forecast"]
        for key, own in (("above_q99", above), ("null_q99", q99), ("null_median", quantile(null["all"], 50)),
                         ("null_max", null["all"][-1]), ("planted_min", values[0]),
                         ("planted_median", quantile(values, 50)), ("planted_max", values[-1])):
            check(f"{name} forecast.{key}", forecast[key], own)
        above, values = counts["control"]
        check(f"{name} control.above_q99", control["above_q99"], above)
        for n, (a, b) in enumerate(zip(sorted(control["draws"]), values)):
            check(f"{name} control.draw_sorted.{n}", a, b)
        values = sorted(keyed.stat(o) for o in r.permutations(keyed, labels, random.Random(16883), 20))
        check(f"{name} null_arm.above_q99", arm["above_q99"], sum(v > q99 for v in values))
        for n, (a, b) in enumerate(zip(sorted(arm["draws"]), values)):
            check(f"{name} null_arm.draw_sorted.{n}", a, b)

        rng = random.Random(16884)
        pairs = []
        keyed_strata = r.strata_of(sub, keys)
        for _ in range(200):
            copy = plant(sub, plain_strata, sub_labels, pages, rng)
            k = r.Design(sub, keyed_strata, copy, cells=keyed.cells)
            used = sum(v > 0 for v in k.v)
            pairs.append((math.fsum(k.z2(k.o)) / used - 1, plain.stat(plain.observed(copy)) - 1))
        with_keys, without = (math.fsum(c) / 200 for c in zip(*pairs))
        ratios = sorted(a / b for a, b in pairs)
        t = theirs("calibration", name)
        for key, own in (("mean_excess_with_keys", with_keys), ("mean_excess_without_keys", without),
                         ("ratio_of_means", with_keys / without), ("ratio_median", quantile(ratios, 50)),
                         ("ratio_q05", quantile(ratios, 5)), ("ratio_q95", quantile(ratios, 95)),
                         ("share_of_copies_at_half_or_more", sum(v >= .5 for v in ratios) / 200),
                         ("share_of_copies_under_a_quarter", sum(v < .25 for v in ratios) / 200)):
            check(f"{name} calibration.{key}", t[key], own)
        if name == "ZL3b":
            own = with_keys / without
            rows.append(["D11 calibration ratio, ratio of means as the reviewed code", "yes", ".805",
                         f"{own:.6g}", ".0005", "yes" if abs(own - .805) <= .0005 else "no"])

        t = score["t1679_design_not_deciding"]
        base = r.Design(toks, r.strata_of(toks, ()), labels)
        bg = r.groups(toks, base.cells)
        bnull, _ = null_of(base, bg, labels)
        bobs = mean_z2(base, bg, base.o)
        for g in bobs:
            check(f"{name} t1679.{NAMES[g]}.cells", t[NAMES[g]]["cells"], len(bg[g]))
            judge(f"{name} t1679.{NAMES[g]}", t[NAMES[g]], bobs[g], bnull[g])

        print(name, "cells |z|>2 with keys, without:",
              sum(abs(a) > 2 for a, _ in z.values()), sum(abs(b) > 2 for _, b in z.values()))
        if name == "ZL3b":
            check("ZL3b README |z|>2 with keys", 42,
                  sum(abs((keyed.o[n] - keyed.e[n]) / math.sqrt(keyed.v[n])) > 2
                      for n in range(len(keyed.cells))))
            check("ZL3b README |z|>2 without keys", 52,
                  sum(abs((plain.o[n] - plain.e[n]) / math.sqrt(plain.v[n])) > 2
                      for n in range(len(keyed.cells))))
            listed = [w for kind in "ei" for a, b, _, _ in cells["twins"][kind] for w in (a, b)]
            check("ZL3b README fewest tokens of a listed word", 31, min(mid[w] for w in listed))


def main(dl):
    with open(OUT / "blind.csv", newline="") as handle:
        for ident, value, target, own, tol, result in list(csv.reader(handle))[1:]:
            own_out, ok = own, result == "pass"
            rows.append([f"{ident} {value}", "yes", target, own_out, tol, "yes" if ok else "no"])
    for name in ("ZL3b", "IT2a"):
        one(dl, name)
    with open(OUT / "checks.csv", "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["number", "deciding", "target", "recount", "tolerance", "match"])
        writer.writerows(rows)
    print(len(rows), "rows;", sum(x[-1] == "no" for x in rows), "mismatches")
    for x in [x for x in rows if x[-1] == "no"][:40]:
        print(x)


if __name__ == "__main__":
    main(sys.argv[1])
