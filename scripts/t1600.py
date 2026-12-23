"""T1600: mid-line rightwardness of ch/sh, o/qo and t/k twins. Method: results/t1600/plan.md.

Usage: t1600.py check | pairs DL | control DL | score DL  [--out DIR]
"""
import json
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t442_ivtff as iv  # noqa: E402
import t442_load  # noqa: E402

FILES = {"GC2a": "GC2a-n.txt", "ZL3b": "ZL3b-n.txt"}
GLYPH_PAIRS = ("ch", "o", "t")
LABEL = {"ch": "ch / sh", "o": "o / qo", "t": "t / k"}
LOCUS = re.compile(r"<(f\w+)\.(\d+),([@+*=~&/!]?)([A-Z]\w?)>\s*(.*)")
HEADER = re.compile(r"<(f\w+)>\s*<!(.*)>")
GLYPH = re.compile(r"@\d{3};|cth|ckh|cph|cfh|ch|sh|.")
SEED, SHUFFLES, MIN_TOKENS, MIN_PAIRS = 1600, 1000, 30, 5
CALIBRATION, STEPS, DRAWS, EPS = 200, 20, 20, 1e-12


def load(lines, table, locators="@+", keep_places=False, keep_bang=False):
    """Paragraph lines as (language, hand, words); a dropped word is None when it keeps its place."""
    meta, out = {}, []
    for raw in lines:
        h = HEADER.match(raw)
        if h:
            meta[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2]))
            continue
        m = LOCUS.match(raw.rstrip("\n"))
        if not m or m[3] not in locators or not m[4].startswith("P"):
            continue
        words = []
        for units in iv.tokens(m[5])[0]:
            native = re.sub(r"@\d{3};", "@", "".join(units))
            word = iv.eva_word(units, table) if table else "".join(units)
            word = word.replace("'", "")
            drop = "?" in word or "?" in native or ("!" in native and not keep_bang)
            words.append(None if drop else word)
        if not keep_places:
            words = [w for w in words if w is not None]
        if len(words) >= 4:
            page = meta.get(m[1], {})
            out.append((page.get("L", "?"), page.get("H", "?"), words))
    return out


def read(dl, name, **options):
    table = t442_load.tables()["GC"] if name == "GC2a" else None
    with open(Path(dl) / "ivtff" / FILES[name], encoding="utf-8") as f:
        return load(f, table, **options)


def mid_counts(lines):
    return Counter(w for _, _, words in lines for w in words[1:-1] if w is not None)


def partners(glyph, word):
    if glyph == "ch":
        return ["sh" + word[2:]] if word.startswith("ch") else []
    if glyph == "o":
        return ["q" + word] if word.startswith("o") else []
    return [word[:i] + "k" + word[i + 1:] for i, c in enumerate(word) if c == "t"]


def family(glyph, word):
    if word is None:
        return False
    return "t" in word if glyph == "t" else word.startswith(glyph)


def twins(counts):
    out = {}
    for g in GLYPH_PAIRS:
        out[g] = sorted({(a, b) for a in counts if counts[a] >= MIN_TOKENS
                         for b in partners(g, a) if counts.get(b, 0) >= MIN_TOKENS})
    return out


def positions(n):
    return [i / (n - 1) for i in range(1, n - 1)]


def totals(lines):
    """type -> [mid-line tokens, summed rightwardness]."""
    out = {}
    for _, _, words in lines:
        for word, r in zip(words[1:-1], positions(len(words))):
            if word is None:
                continue
            cell = out.setdefault(word, [0, 0.0])
            cell[0] += 1
            cell[1] += r
    return out


def statistic(pairs, sums):
    """(D, pairs present, pairs in the stated direction, per-pair rows)."""
    num = den = 0
    ahead, rows = 0, []
    for a, b in pairs:
        if a not in sums or b not in sums:
            continue
        (na, sa), (nb, sb) = sums[a], sums[b]
        d = sa / na - sb / nb
        num += d * (na + nb)
        den += na + nb
        ahead += d > EPS
        rows.append((a, b, na, nb, sa / na, sb / nb, d))
    return (num / den if den else None), len(rows), ahead, rows


def stratified(pairs, sums):
    strata = {}
    for side, words in enumerate((sorted({a for a, _ in pairs}), sorted({b for _, b in pairs}))):
        for w in words:
            if w not in sums:
                continue
            cell = strata.setdefault(len(GLYPH.findall(w)), [[0, 0.0], [0, 0.0]])[side]
            cell[0] += sums[w][0]
            cell[1] += sums[w][1]
    num = den = 0
    for length in sorted(strata):
        (na, sa), (nb, sb) = strata[length]
        if na and nb:
            num += (sa / na - sb / nb) * (na + nb)
            den += na + nb
    return num / den if den else None


def side_means(rows):
    na, nb = sum(r[2] for r in rows), sum(r[3] for r in rows)
    return sum(r[2] * r[4] for r in rows) / na, sum(r[3] * r[5] for r in rows) / nb


def shuffled_totals(lines, tracked, groups, shuffles=SHUFFLES):
    """Per shuffle and group, type -> [tokens, summed rightwardness] for the tracked types."""
    rnd = random.Random(SEED)
    plan = []
    for lang, hand, words in lines:
        keys = [k for k, (f, v) in groups.items() if f is None or (lang, hand)[f] == v]
        mid = [w if w in tracked else None for w in words[1:-1]]
        plan.append((keys, mid, positions(len(words))))
    for _ in range(shuffles):
        out = {k: {} for k in groups}
        for keys, mid, places in plan:
            places = places[:]
            rnd.shuffle(places)
            for word, r in zip(mid, places):
                if word is None:
                    continue
                for k in keys:
                    cell = out[k].setdefault(word, [0, 0.0])
                    cell[0] += 1
                    cell[1] += r
        yield out


def nulls(lines, lists, groups):
    """(group, glyph) -> sorted null values of D."""
    tracked = {w for pairs in lists.values() for p in pairs for w in p}
    out = {(k, g): [] for k in groups for g in lists}
    for shuffle in shuffled_totals(lines, tracked, groups):
        for k in groups:
            for g, pairs in lists.items():
                d = statistic(pairs, shuffle[k])[0]
                if d is not None:
                    out[k, g].append(d)
    for values in out.values():
        values.sort()
    return out


def percentile99(values):
    return values[math.ceil(len(values) * 99 / 100) - 1]


def judge(pairs, sums, null):
    d, present, ahead, rows = statistic(pairs, sums)
    if d is None:
        return None
    strata = stratified([(r[0], r[1]) for r in rows], sums)
    a, b = side_means(rows)
    q99 = percentile99(null)
    checks = {"above_q99": d > q99, "strata_sign": strata is not None and strata > 0,
              "two_thirds": 3 * ahead >= 2 * present}
    return {"D": d, "mean_a": a, "mean_b": b, "strata": strata, "pairs": present, "ahead": ahead, "q99": q99,
            "p": (1 + sum(v >= d - EPS for v in null)) / (1 + len(null)), "checks": checks,
            "pass": all(checks.values())}


def copy_of(lines, glyph, seed, p):
    """A within-line shuffled copy with family words moved rightwards with probability p."""
    rnd = random.Random(seed)
    out = []
    for lang, hand, words in lines:
        mid = words[1:-1]
        rnd.shuffle(mid)
        movers = [i for i, w in enumerate(mid) if family(glyph, w)]
        for i in reversed(movers):
            move, pick = rnd.random(), rnd.random()
            if move >= p:
                continue
            free = [j for j in range(i + 1, len(mid)) if not family(glyph, mid[j])]
            if free:
                j = free[int(pick * len(free))]
                mid[i], mid[j] = mid[j], mid[i]
        out.append((lang, hand, [words[0], *mid, words[-1]]))
    return out


def calibrate(lines, pairs, glyph, target):
    def mean_d(p):
        return sum(statistic(pairs, totals(copy_of(lines, glyph, f"{SEED}:calibrate:{glyph}:{k}", p)))[0]
                   for k in range(CALIBRATION)) / CALIBRATION
    top = mean_d(1.0)
    if top < target:
        return 1.0, top, True
    low, high = 0.0, 1.0
    for _ in range(STEPS):
        middle = (low + high) / 2
        if mean_d(middle) < target:
            low = middle
        else:
            high = middle
    p = (low + high) / 2
    return p, mean_d(p), False


def dump(out, name, data):
    (out / name).write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def fmt(v, signed=True):
    return "-" if v is None else f"{v:+.4f}" if signed else f"{v:.4f}"


def run_pairs(dl, out):
    data, md = {}, ["# T1600 twin pairs", "", "Mid-line token counts only; no position is read.", ""]
    for name in FILES:
        lines = read(dl, name)
        counts = mid_counts(lines)
        lists = twins(counts)
        data[name] = {"lines": len(lines), "mid_tokens": sum(counts.values()),
                      "pairs": {g: [[a, b, counts[a], counts[b]] for a, b in v] for g, v in lists.items()}}
        md += [f"## {name}", "", f"{len(lines):,} lines, {sum(counts.values()):,} mid-line tokens.", ""]
        for g in GLYPH_PAIRS:
            md += [f"### {LABEL[g]}: {len(lists[g])} twin pairs", "", "| A | B | A tokens | B tokens |",
                   "|---|---|---:|---:|"]
            md += [f"| `{a}` | `{b}` | {counts[a]} | {counts[b]} |" for a, b in lists[g]]
            md.append("")
    dump(out, "pairs.json", data)
    (out / "pairs.md").write_text("\n".join(md), encoding="utf-8")


def stored_pairs(out, name):
    stored = json.loads((out / "pairs.json").read_text())[name]["pairs"]
    return {g: [(a, b) for a, b, _, _ in stored[g]] for g in GLYPH_PAIRS}


def run_control(dl, out):
    gc, zl = read(dl, "GC2a"), read(dl, "ZL3b")
    lists, zl_lists = stored_pairs(out, "GC2a"), stored_pairs(out, "ZL3b")
    if lists != twins(mid_counts(gc)) or zl_lists != twins(mid_counts(zl)):
        raise ValueError("committed pair lists differ from the loader")
    graded = [g for g in GLYPH_PAIRS if len(lists[g]) >= MIN_PAIRS]
    null = nulls(gc, {g: lists[g] for g in graded}, {"all": (None, None)})
    zl_sums = totals(zl)
    data = {}
    for g in graded:
        zl_d = statistic(zl_lists[g], zl_sums)[0]
        row = {"zl_D": zl_d, "target": None if zl_d is None else zl_d / 2, "q99": percentile99(null["all", g])}
        data[g] = row
        if zl_d is None or zl_d <= 0:
            row["gate"] = False
            continue
        row["p"], row["calibrated_D"], row["short_of_target"] = calibrate(gc, lists[g], g, zl_d / 2)
        for arm, p in (("planted", row["p"]), ("unplanted", 0.0)):
            runs = [judge(lists[g], totals(copy_of(gc, g, f"{SEED}:{arm}:{g}:{k}", p)), null["all", g])
                    for k in range(DRAWS)]
            row[arm] = {"passes": sum(r["pass"] for r in runs), "draws": runs,
                        **{c: sum(r["checks"][c] for r in runs) for c in runs[0]["checks"]},
                        "mean_D": sum(r["D"] for r in runs) / DRAWS}
        row["gate"] = row["planted"]["passes"] >= 18 and row["unplanted"]["passes"] <= 1
    dump(out, "control.json", data)
    md = ["# T1600 control", "", "Copies of GC2a shuffled within each line. Counts are of 20 copies.", "",
          "| Pair | ZL3b D | Target | p | Mean planted D | Null q99 | Arm | Above q99 | Strata sign | 2/3 pairs "
          "| All three | Gate |", "|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---|"]
    for g, row in data.items():
        head = f"| {LABEL[g]} | {fmt(row['zl_D'])} | {fmt(row['target'])} |"
        gate = "passes" if row["gate"] else "**control-failed**"
        if "p" not in row:
            md.append(f"{head} - | - | {fmt(row['q99'])} | - | - | - | - | - | {gate} |")
            continue
        for arm in ("planted", "unplanted"):
            a = row[arm]
            md.append(f"{head} {row['p']:.4f} | {fmt(a['mean_D']) if arm == 'planted' else '-'} | {fmt(row['q99'])} | "
                      f"{arm} | {a['above_q99']} | {a['strata_sign']} | {a['two_thirds']} | {a['passes']} | {gate} |")
    md += [""] + [f"{LABEL[g]}: {len(lists[g])} GC2a twin pairs, fewer than 5, so undecided."
                  for g in GLYPH_PAIRS if g not in graded]
    (out / "control.md").write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")


def groups_of(lines):
    out = {"all": (None, None)}
    out.update({f"Currier {v}": (0, v) for v in sorted({l[0] for l in lines})})
    out.update({f"hand {v}": (1, v) for v in sorted({l[1] for l in lines})})
    return out


def breakdown(lines, lists):
    groups = groups_of(lines)
    null = nulls(lines, lists, groups)
    out = {}
    for k, (field, value) in groups.items():
        sums = totals([l for l in lines if field is None or l[field] == value])
        out[k] = {g: judge(pairs, sums, null[k, g]) if null[k, g] else None for g, pairs in lists.items()}
        for g, row in out[k].items():
            if row and k == "all":
                row["rows"] = statistic(lists[g], sums)[3]
                row["null_max"] = null[k, g][-1]
                row["null_min"] = null[k, g][0]
    return out


def overall(outcomes):
    values = list(outcomes.values())
    if all(v == "passes" for v in values):
        return "supported"
    if all(v == "fails" for v in values):
        return "refuted"
    if "passes" in values and "fails" in values:
        return "mixed"
    return "control-failed" if "control-failed" in values else "undecided"


def table(result, title):
    md = [f"## {title}", "", "| Group | Pair | A | B | D | Null q99 | p | Strata | Twins ahead | Passes |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for k, rows in result.items():
        for g, r in rows.items():
            if r is None:
                md.append(f"| {k} | {LABEL[g]} | - | - | - | - | - | - | - | - |")
                continue
            md.append(f"| {k} | {LABEL[g]} | {r['mean_a']:.4f} | {r['mean_b']:.4f} | {fmt(r['D'])} | {fmt(r['q99'])} | "
                      f"{r['p']:.4f} | {fmt(r['strata'])} | {r['ahead']}/{r['pairs']} | {'yes' if r['pass'] else 'no'} |")
    return md + [""]


def run_score(dl, out):
    control = json.loads((out / "control.json").read_text())
    lists = stored_pairs(out, "GC2a")
    graded = [g for g in GLYPH_PAIRS if g in control and control[g]["gate"]]
    data = {"ZL3b": breakdown(read(dl, "ZL3b"), stored_pairs(out, "ZL3b"))}
    if graded:
        data["GC2a"] = breakdown(read(dl, "GC2a"), {g: lists[g] for g in graded})
        data["variants"] = {}
        for label, options in (("with *P lines", {"locators": "@+*"}), ("dropped words keep places",
                               {"keep_places": True}), ("! words kept as sh", {"keep_bang": True})):
            lines = read(dl, "GC2a", **options)
            own = twins(mid_counts(lines))
            own = {g: own[g] for g in graded}
            null = nulls(lines, own, {"all": (None, None)})
            sums = totals(lines)
            data["variants"][label] = {g: judge(own[g], sums, null["all", g]) for g in graded}
    outcomes = {}
    for g in GLYPH_PAIRS:
        if len(lists[g]) < MIN_PAIRS:
            outcomes[g] = "undecided"
        elif g not in graded:
            outcomes[g] = "control-failed"
        else:
            outcomes[g] = "passes" if data["GC2a"]["all"][g]["pass"] else "fails"
    data["outcomes"], data["verdict"] = outcomes, overall(outcomes)
    dump(out, "score.json", data)
    md = ["# T1600 score", "", f"Verdict: **{data['verdict']}**. " +
          ", ".join(f"{LABEL[g]} {v}" for g, v in outcomes.items()) + ".", "",
          "A and B are the mean mid-line rightwardness of each twin side. D is A minus B within twin pairs.", ""]
    if graded:
        md += table(data["GC2a"], "GC2a (deciding row: all)")
        md += table(data["variants"], "GC2a, other readings of the loader (not deciding)")
    md += table(data["ZL3b"], "ZL3b (exploratory)")
    (out / "score.md").write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")


def check():
    toy = ["<f1r>      <! $L=A $H=1>", "<f1r.1,@P0>  <%>1o.2o.!o.?.o,4o<->k9<$>", "<f1r.2,*P0>  o.o.o.o",
           "<fRos.3,+Pb>  o.o.o", "<f1r.4,+P0>  [1:2]o.{h9}.o.o"]
    table_ = {"1": "ch", "2": "sh", "o": "o", "4": "q", "9": "y", "k": "t", "h": "k", "!": "sh"}
    got = load(toy, table_)
    assert got == [("A", "1", ["cho", "sho", "o", "qo", "ty"]), ("A", "1", ["cho", "ky", "o", "o"])], got
    assert load(toy, table_, keep_places=True)[0][2] == ["cho", "sho", None, None, "o", "qo", "ty"]
    assert load(toy, table_, keep_bang=True)[0][2][2] == "sho"
    assert len(load(toy, table_, locators="@+*")) == 3
    assert [partners("t", "tot"), partners("o", "ol"), partners("ch", "chy")] == [["kot", "tok"], ["qol"], ["shy"]]
    lines = [("A", "1", ["x", "shy", "chy", "x"])]
    sums = totals(lines)
    d, present, ahead, _ = statistic([("chy", "shy")], sums)
    assert abs(d - 1 / 3) < 1e-9 and (present, ahead) == (1, 1)
    assert abs(stratified([("chy", "shy")], sums) - 1 / 3) < 1e-9
    values = [s["all"]["chy"][1] for s in shuffled_totals(lines, {"chy"}, {"all": (None, None)}, 200)]
    assert set(values) == {1 / 3, 2 / 3}
    assert percentile99(list(range(1000))) == 989
    moved = copy_of([("A", "1", ["x", "chy", "a", "b", "x"])], "ch", "s", 1.0)[0][2]
    assert moved[0] == moved[-1] == "x" and sorted(moved[1:-1]) == ["a", "b", "chy"]
    assert overall({"ch": "passes", "o": "control-failed", "t": "fails"}) == "mixed"
    assert overall({"ch": "passes", "o": "passes", "t": "undecided"}) == "undecided"
    print("check passed")


def main():
    args = sys.argv[1:]
    out = Path(__file__).resolve().parents[1] / "results" / "t1600"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, dl = args
    out.mkdir(parents=True, exist_ok=True)
    {"pairs": run_pairs, "control": run_control, "score": run_score}[phase](dl, out)


if __name__ == "__main__":
    main()
