"""T1642: does the in-line drift reset at each line or build up through the paragraph? Method: results/t1642/plan.md.

Usage: t1642.py check | pairs DL | control DL | score DL  [--out DIR]
"""
import json
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t442_ivtff as iv  # noqa: E402
import t442_load  # noqa: E402
import t1600  # noqa: E402

FILES = {"GC2a": "GC2a-n.txt", "IT2a": "IT2a-n.txt"}
CLASSES, LABEL = t1600.GLYPH_PAIRS, t1600.LABEL
SEED, BOOTSTRAPS, COPIES, MIN_LINES, MIN_PAIRS, BAR = 1642, 1000, 20, 3, 5, 18
BAND, PLANT_C, PLANT_R = 0.03, 0.0528, 0.04
ARMS = (("planted_c", "c", PLANT_C), ("planted_r", "r", PLANT_R), ("planted_r_large", "r", 0.12))


def load(raw_lines, table):
    """Paragraphs as (page, language, lines); a line is (scored, words); a word is (text or None, glyphs)."""
    meta, out, cur = {}, [], None
    for raw in raw_lines:
        h = t1600.HEADER.match(raw)
        if h:
            meta[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2]))
            continue
        m = t1600.LOCUS.match(raw.rstrip("\n"))
        if not m or not m[4].startswith("P"):
            continue
        if "<%>" in m[5]:
            if cur is not None:
                raise ValueError(f"{m[1]}.{m[2]}: paragraph opens inside a paragraph")
            cur = (m[1], [])
        if cur is None or cur[0] != m[1]:
            raise ValueError(f"{m[1]}.{m[2]}: paragraph line outside a paragraph")
        words = []
        for units in iv.tokens(m[5])[0]:
            native = re.sub(r"@\d{3};", "@", "".join(units))
            word = iv.eva_word(units, table) if table else "".join(units)
            word = word.replace("'", "")
            drop = "?" in word or "?" in native or "!" in native
            words.append((None if drop else word, len(t1600.GLYPH.findall(word))))
        cur[1].append((m[3] in "@+", words))
        if "<$>" in m[5]:
            out.append((cur[0], meta.get(cur[0], {}).get("L", "?"), cur[1]))
            cur = None
    if cur is not None:
        raise ValueError("last paragraph is not closed")
    return out


def read(dl, name):
    table = t442_load.tables()["GC"] if name == "GC2a" else None
    with open(Path(dl) / "ivtff" / FILES[name], encoding="utf-8") as f:
        return load(f, table)


def sample(paras):
    return [p for p in paras if len(p[2]) >= MIN_LINES]


def mid_tokens(para):
    """(line number, word, glyphs before it, its glyphs, paragraph glyphs, r) for each mid-line token."""
    lines = para[2]
    total = sum(g for _, words in lines for _, g in words)
    before = 0
    for number, (scored, words) in enumerate(lines):
        starts = []
        for _, glyphs in words:
            starts.append(before)
            before += glyphs
        kept = [k for k, (w, _) in enumerate(words) if w is not None]
        if not scored or len(kept) < 4:
            continue
        for k, r in zip(kept[1:-1], t1600.positions(len(kept))):
            yield number, words[k][0], starts[k], words[k][1], total, r


def mid_counts(paras):
    return Counter(t[1] for p in paras for t in mid_tokens(p))


def twin_list(lists):
    return [(g, a, b) for g in CLASSES for a, b in lists[g]]


def index_of(twins):
    out = {}
    for t, (_, a, b) in enumerate(twins):
        out.setdefault(a, []).append((t, 1))
        out.setdefault(b, []).append((t, 0))
    return out


def rows_of(paras, twins, own_out=False, skip_first=False):
    """Per paragraph, [twin, A form, r, c] for every twin membership of every mid-line token."""
    index = index_of(twins)
    out = []
    for para in paras:
        rows = []
        for number, word, before, own, total, r in mid_tokens(para):
            if skip_first and number == 0:
                continue
            for t, y in index.get(word, ()):
                rows.append([t, y, r, before / (total - own if own_out else total)])
        out.append(rows)
    return out


def cells(rows, klass, twin_centred=False):
    """Sufficient statistics per paragraph: per twin [n, y, r, c], per class [n, r, c, rr, cc, rc, ry, cy]."""
    shift = {}
    if twin_centred:
        sums = {}
        for para in rows:
            for t, _, r, c in para:
                s = sums.setdefault(t, [0, 0.0, 0.0])
                s[0] += 1
                s[1] += r
                s[2] += c
        shift = {t: (s[1] / s[0], s[2] / s[0]) for t, s in sums.items()}
    out = []
    for para in rows:
        per_twin, per_class = {}, {}
        for t, y, r, c in para:
            if twin_centred:
                r, c = r - shift[t][0], c - shift[t][1]
            a = per_twin.setdefault(t, [0, 0, 0.0, 0.0])
            a[0] += 1
            a[1] += y
            a[2] += r
            a[3] += c
            b = per_class.setdefault(klass[t], [0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
            for i, v in enumerate((1, r, c, r * r, c * c, r * c, r * y, c * y)):
                b[i] += v
        out.append(([(t, *v) for t, v in per_twin.items()], list(per_class.items())))
    return out


def solve(s11, s22, s12, s1y, s2y):
    det = s11 * s22 - s12 * s12
    return (s22 * s1y - s12 * s2y) / det, (s11 * s2y - s12 * s1y) / det


def fit(stats, weights, klass):
    """{"pooled" or class: (b_r, b_c)}: y centred within twin, one intercept per class."""
    twin = [[0, 0, 0.0, 0.0] for _ in klass]
    group = {}
    for (per_twin, per_class), m in zip(stats, weights):
        if not m:
            continue
        for t, n, y, r, c in per_twin:
            a = twin[t]
            a[0] += m * n
            a[1] += m * y
            a[2] += m * r
            a[3] += m * c
        for k, values in per_class:
            b = group.get(k)
            if b is None:
                b = group[k] = [0.0] * 8
            for i in range(8):
                b[i] += m * values[i]
    centre = {k: [0.0, 0.0] for k in group}
    for t, (n, y, r, c) in enumerate(twin):
        if n:
            centre[klass[t]][0] += y / n * r
            centre[klass[t]][1] += y / n * c
    out, pooled = {}, [0.0] * 5
    for k in CLASSES:
        if k not in group:
            continue
        n, r, c, rr, cc, rc, ry, cy = group[k]
        part = (rr - r * r / n, cc - c * c / n, rc - r * c / n, ry - centre[k][0], cy - centre[k][1])
        pooled = [p + q for p, q in zip(pooled, part)]
        out[k] = solve(*part)
    out["pooled"] = solve(*pooled)
    return out


def interval(values):
    """The 25th smallest and 25th largest of 1,000: a 95% percentile interval."""
    values = sorted(values)
    edge = math.ceil(len(values) / 40) - 1
    return values[edge], values[-1 - edge]


def estimate(rows, klass, twin_centred=False, bootstraps=BOOTSTRAPS):
    """{"pooled" or class: {"n", "b_r", "r_low", "r_high", "b_c", "c_low", "c_high"}}."""
    stats = cells(rows, klass, twin_centred)
    n = len(stats)
    point = fit(stats, [1] * n, klass)
    draws = {k: ([], []) for k in point}
    rnd = random.Random(SEED)
    for _ in range(bootstraps):
        weights = [0] * n
        for _ in range(n):
            weights[rnd.randrange(n)] += 1
        for k, (br, bc) in fit(stats, weights, klass).items():
            draws[k][0].append(br)
            draws[k][1].append(bc)
    out = {}
    for k, (br, bc) in point.items():
        (r_low, r_high), (c_low, c_high) = interval(draws[k][0]), interval(draws[k][1])
        count = sum(k in ("pooled", klass[row[0]]) for para in rows for row in para)
        out[k] = {"n": count, "b_r": br, "r_low": r_low, "r_high": r_high, "b_c": bc, "c_low": c_low,
                  "c_high": c_high}
    return out


def copy_of(paras, seed):
    """Mid-line words shuffled within each line, then lines shuffled within each paragraph."""
    rnd = random.Random(seed)
    out = []
    for page, language, lines in paras:
        new = []
        for scored, words in lines:
            words = words[:]
            mid = [k for k, (w, _) in enumerate(words) if w is not None][1:-1]
            moved = [words[k] for k in mid]
            rnd.shuffle(moved)
            for k, word in zip(mid, moved):
                words[k] = word
            new.append((scored, words))
        rnd.shuffle(new)
        out.append((page, language, new))
    return out


def plant(rows, var, delta, seed):
    """Flip A/B forms so that the chance of A rises by delta per unit of r or c within each twin."""
    at = {"r": 2, "c": 3}[var]
    sums = {}
    for para in rows:
        for row in para:
            s = sums.setdefault(row[0], [0, 0, 0.0])
            s[0] += 1
            s[1] += row[1]
            s[2] += row[at]
    rnd = random.Random(seed)
    for para in rows:
        for row in para:
            n, a, x = sums[row[0]]
            share, d, u = a / n, delta * (row[at] - x / n), rnd.random()
            if d > 0 and not row[1]:
                chance = d / (1 - share)
            elif d < 0 and row[1]:
                chance = -d / share
            else:
                continue
            if chance > 1:
                raise ValueError(f"flip chance {chance} above 1 in twin {row[0]}")
            if u < chance:
                row[1] = 1 - row[1]
    return rows


def excludes_zero(low, high):
    return low > 0 or high < 0


def verdict(row):
    if row["c_low"] > 0:
        return "supported"
    if row["c_high"] >= 0 and -BAND <= row["c_low"] and row["c_high"] <= BAND and row["r_low"] > 0:
        return "refuted"
    return "mixed"


def margin(counts, lists):
    """(rows, expected SE of b_c) from type counts, taking the variance of c as 1/12."""
    n = v = 0
    for _, a, b in twin_list(lists):
        n += counts[a] + counts[b]
        v += counts[a] * counts[b] / (counts[a] + counts[b])
    return n, math.sqrt(v / n / (n / 12))


def run_pairs(dl, out):
    data = {}
    md = ["# T1642 twin pairs", "", "Mid-line token counts in paragraphs of at least 3 lines. No position is read.", ""]
    for name in FILES:
        paras = read(dl, name)
        table = t442_load.tables()["GC"] if name == "GC2a" else None
        with open(Path(dl) / "ivtff" / FILES[name], encoding="utf-8") as f:
            if mid_counts(paras) != t1600.mid_counts(t1600.load(f, table)):
                raise ValueError(f"{name}: mid-line tokens differ from T1600's loader")
        used = sample(paras)
        counts = mid_counts(used)
        lists = t1600.twins(counts)
        n, se = margin(counts, lists)
        data[name] = {"paragraphs_all": len(paras), "paragraphs": len(used),
                      "lines": sum(len(p[2]) for p in used), "mid_tokens": sum(counts.values()),
                      "rows": n, "expected_se_b_c": se,
                      "pairs": {g: [[a, b, counts[a], counts[b]] for a, b in v] for g, v in lists.items()}}
        md += [f"## {name}", "",
               f"{len(used):,} of {len(paras):,} paragraphs, {data[name]['lines']:,} lines, "
               f"{sum(counts.values()):,} mid-line tokens, {n:,} twin rows.", "",
               f"Expected SE of b_c from the counts alone: {se:.4f}. A +{PLANT_R:.2f} effect is {PLANT_R / se:.2f} SE. "
               f"The expected half-width of the 95% interval is {1.96 * se:.4f}.", ""]
        for g in CLASSES:
            md += [f"### {LABEL[g]}: {len(lists[g])} twin pairs", "", "| A | B | A tokens | B tokens |",
                   "|---|---|---:|---:|"]
            md += [f"| `{a}` | `{b}` | {counts[a]} | {counts[b]} |" for a, b in lists[g]]
            md.append("")
    t1600.dump(out, "pairs.json", data)
    (out / "pairs.md").write_text("\n".join(md), encoding="utf-8")


def stored_twins(out, name, paras):
    stored = json.loads((out / "pairs.json").read_text())[name]["pairs"]
    lists = {g: [(a, b) for a, b, _, _ in stored[g]] for g in CLASSES}
    if lists != t1600.twins(mid_counts(paras)):
        raise ValueError(f"{name}: committed pair lists differ from the loader")
    return lists


def run_control(dl, out):
    paras = sample(read(dl, "GC2a"))
    lists = stored_twins(out, "GC2a", paras)
    if any(len(lists[g]) < MIN_PAIRS for g in CLASSES):
        t1600.dump(out, "control.json", {"gate": False, "outcome": "undecided", "arms": {}})
        (out / "control.md").write_text("# T1642 control\n\nUndecided: fewer than 5 twin pairs in a class.\n")
        return
    twins = twin_list(lists)
    klass = [g for g, _, _ in twins]
    arms = {}
    for arm, var, delta in ARMS:
        draws = []
        for k in range(COPIES):
            seed = f"{SEED}:{arm}:{k}"
            rows = plant(rows_of(copy_of(paras, seed), twins), var, delta, seed + ":plant")
            row = estimate(rows, klass)["pooled"]
            row["passes"] = excludes_zero(row["c_low"], row["c_high"]) == (var == "c")
            draws.append(row)
            print(f"{arm} {k}: b_c {row['b_c']:+.4f}", flush=True)
        arms[arm] = {"delta": delta, "var": var, "passes": sum(d["passes"] for d in draws), "draws": draws,
                     **{f"mean_{key}": sum(d[key] for d in draws) / COPIES for key in ("b_r", "b_c")}}
    gate = arms["planted_c"]["passes"] >= BAR and arms["planted_r"]["passes"] >= BAR
    t1600.dump(out, "control.json", {"gate": gate, "outcome": "passes" if gate else "control-failed", "arms": arms})
    md = ["# T1642 control", "", "GC2a copies shuffled within lines, then lines within paragraphs, then planted. "
          "Counts are of 20 copies.", "",
          "| Arm | Plant | Mean b_r | Mean b_c | b_c interval wanted | Copies that give it | Bar | Result |",
          "|---|---|---:|---:|---|---:|---:|---|"]
    for arm, var, delta in ARMS:
        a = arms[arm]
        wanted = "excludes 0" if var == "c" else "includes 0"
        deciding = arm != "planted_r_large"
        result = ("passes" if a["passes"] >= BAR else "**fails**") if deciding else "not deciding"
        md.append(f"| {arm} | +{delta:.4f} in {var} | {a['mean_b_r']:+.4f} | {a['mean_b_c']:+.4f} | {wanted} | "
                  f"{a['passes']} | {BAR if deciding else '-'} | {result} |")
    md += ["", f"Gate: **{'passes' if gate else 'control-failed'}**."]
    for arm, _, _ in ARMS:
        md += ["", f"## {arm}", "", "| Copy | b_r | b_r interval | b_c | b_c interval |", "|---:|---:|---|---:|---|"]
        md += [f"| {k} | {d['b_r']:+.4f} | {d['r_low']:+.4f} to {d['r_high']:+.4f} | {d['b_c']:+.4f} | "
               f"{d['c_low']:+.4f} to {d['c_high']:+.4f} |" for k, d in enumerate(arms[arm]["draws"])]
    (out / "control.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def table(result, title):
    md = [f"## {title}", "", "| Group | Fit | Rows | b_r | b_r interval | b_c | b_c interval |",
          "|---|---|---:|---:|---|---:|---|"]
    for group, rows in result.items():
        for k, r in rows.items():
            md.append(f"| {group} | {LABEL.get(k, k)} | {r['n']:,} | {r['b_r']:+.4f} | {r['r_low']:+.4f} to "
                      f"{r['r_high']:+.4f} | {r['b_c']:+.4f} | {r['c_low']:+.4f} to {r['c_high']:+.4f} |")
    return md + [""]


def run_score(dl, out):
    control = json.loads((out / "control.json").read_text())
    if not control["gate"]:
        raise SystemExit(f"{control['outcome']}: the manuscript is not scored")
    data = {}
    for name in FILES:
        paras = sample(read(dl, name))
        twins = twin_list(stored_twins(out, name, paras))
        klass = [g for g, _, _ in twins]
        rows = rows_of(paras, twins)
        main_fit = {"all": estimate(rows, klass)}
        for language in ("A", "B"):
            part = [p for p in paras if p[1] == language]
            main_fit[f"Currier {language}"] = estimate(rows_of(part, twins), klass)
        other = {"own glyphs out of the total": estimate(rows_of(paras, twins, own_out=True), klass),
                 "without first lines": estimate(rows_of(paras, twins, skip_first=True), klass),
                 "r and c centred within twin": estimate(rows, klass, twin_centred=True)}
        data[name] = {"main": main_fit, "other": other}
    data["verdict"] = verdict(data["GC2a"]["main"]["all"]["pooled"])
    t1600.dump(out, "score.json", data)
    md = ["# T1642 score", "", f"Verdict: **{data['verdict']}** (GC2a, pooled b_c).", ""]
    for name in FILES:
        role = "deciding row: all, pooled" if name == "GC2a" else "exploratory"
        md += table(data[name]["main"], f"{name} ({role})")
        md += table(data[name]["other"], f"{name}, other choices (not deciding)")
    (out / "score.md").write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")


def check():
    toy = ["<f1r>      <! $L=A>", "<f1r.1,@P0>  <%>ol.chy.qo?.shy.ol", "<f1r.2,*P0>  daiin.ol",
           "<f1r.3,+P0>  ol.chy.shy.ol<$>"]
    paras = load(toy, None)
    assert [len(p[2]) for p in paras] == [3] and paras[0][1] == "A"
    got = list(mid_tokens(paras[0]))
    total = 2 + 2 + 3 + 2 + 2 + 5 + 2 + 2 + 2 + 2 + 2
    assert [g[:2] for g in got] == [(0, "chy"), (0, "shy"), (2, "chy"), (2, "shy")], got
    assert got[0][2:] == (2, 2, total, 1 / 3) and got[1][2] == 7 and got[3][2] == 22, got
    rows = rows_of(paras, [("ch", "chy", "shy")])
    assert [r[:2] for r in rows[0]] == [[0, 1], [0, 0], [0, 1], [0, 0]]
    assert len(rows_of(paras, [("ch", "chy", "shy")], skip_first=True)[0]) == 2
    rnd = random.Random(0)
    twins = [("ch", "a", "b"), ("ch", "c", "d"), ("o", "e", "f")]
    klass = [g for g, _, _ in twins]
    made = [[[t, int(rnd.random() < 0.2 + 0.15 * t + 0.1 * r + 0.3 * c), r, c]
             for t, r, c in ((rnd.randrange(3), rnd.random(), rnd.random()) for _ in range(40))] for _ in range(100)]
    flat = [row for p in made for row in p]

    def mean(rows, i):
        return sum(r[i] for r in rows) / len(rows)

    by_twin = {t: [r for r in flat if r[0] == t] for t in range(3)}
    by_class = {g: [r for r in flat if klass[r[0]] == g] for g in ("ch", "o")}
    for centred in (False, True):
        home = [by_twin[r[0]] if centred else by_class[klass[r[0]]] for r in flat]
        x = [[r[2] - mean(h, 2), r[3] - mean(h, 3)] for r, h in zip(flat, home)]
        y = [r[1] - mean(by_twin[r[0]], 1) for r in flat]
        direct = solve(sum(a * a for a, _ in x), sum(b * b for _, b in x), sum(a * b for a, b in x),
                       sum(a * v for (a, _), v in zip(x, y)), sum(b * v for (_, b), v in zip(x, y)))
        got_fit = fit(cells(made, klass, twin_centred=centred), [1] * 100, klass)["pooled"]
        assert all(abs(a - b) < 1e-9 for a, b in zip(got_fit, direct)), (got_fit, direct)
    doubled = fit(cells(made, klass), [2] * 100, klass)["pooled"]
    repeated = fit(cells(made + made, klass), [1] * 200, klass)["pooled"]
    assert all(abs(a - b) < 1e-9 for a, b in zip(doubled, repeated)), (doubled, repeated)
    assert interval(range(1000)) == (24, 975)
    big = [[[0, int(rnd.random() < 0.5), rnd.random(), rnd.random()] for _ in range(100000)]]
    slope = fit(cells(plant(big, "c", 0.2, "s"), ["ch"]), [1], ["ch"])["pooled"]
    assert abs(slope[1] - 0.2) < 0.02 and abs(slope[0]) < 0.02, slope
    copy = copy_of(paras, "s")
    assert sorted(t[1] for t in mid_tokens(copy[0])) == ["chy", "chy", "shy", "shy"]
    row = {"c_low": 0.01, "c_high": 0.05, "r_low": 0.05}
    assert verdict(row) == "supported"
    assert verdict({**row, "c_low": -0.01, "c_high": 0.015}) == "refuted"
    assert verdict({**row, "c_low": -0.035, "c_high": 0.015}) == "mixed"
    assert verdict({**row, "c_low": -0.05, "c_high": -0.01}) == "mixed"
    print("check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1642"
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
