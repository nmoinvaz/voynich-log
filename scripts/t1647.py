"""T1647: does T1642's build-up reset at each paragraph or run down the page? Method: results/t1647/plan.md.

Usage: t1647.py check | power DL | control DL | score DL  [--out DIR]
"""
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1642  # noqa: E402

t1600 = t1642.t1600
CLASSES, LABEL, FILES = t1642.CLASSES, t1642.LABEL, t1642.FILES
SEED, BOOTSTRAPS, COPIES, MIN_PAGE_PARAS, MIN_PAIRS, BAR = 1647, 1000, 20, 2, 5, 18
PLANT, POWER_BAR = 0.055, 0.90
VARS = ("r", "c", "g")
ARMS = (("planted_c", "c"), ("planted_g", "g"), ("null", None))


def pages_of(paras):
    """(page, language, paragraphs) for pages with at least 2 paragraphs of at least 3 lines."""
    pages = {}
    for para in paras:
        pages.setdefault(para[0], []).append(para)
    return [(page, found[0][1], found) for page, found in pages.items()
            if len(t1642.sample(found)) >= MIN_PAGE_PARAS]


def glyph_count(para):
    return sum(g for _, words in para[2] for _, g in words)


def rows_of(pages, twins, skip_first=False):
    """Per page, [twin, A form, r, c, g] for every twin membership of every mid-line token."""
    index = t1642.index_of(twins)
    out = []
    for _, _, paras in pages:
        page_total, start, rows = sum(map(glyph_count, paras)), 0, []
        for para in paras:
            if len(para[2]) >= t1642.MIN_LINES:
                for number, word, before, _, total, r in t1642.mid_tokens(para):
                    if skip_first and number == 0:
                        continue
                    for t, y in index.get(word, ()):
                        rows.append([t, y, r, before / total, (start + before) / page_total])
            start += glyph_count(para)
        out.append(rows)
    return out


def cells(rows, klass):
    """Per page: per twin (t, n, y, sums of x), per class [n, sums of x, x products, x times y]."""
    out = []
    for page in rows:
        per_twin, per_class = {}, {}
        for row in page:
            t, y, x = row[0], row[1], row[2:]
            k = len(x)
            a = per_twin.get(t)
            if a is None:
                a = per_twin[t] = [0] * (2 + k)
            a[0] += 1
            a[1] += y
            for i in range(k):
                a[2 + i] += x[i]
            b = per_class.get(klass[t])
            if b is None:
                b = per_class[klass[t]] = [0.0] * (1 + 2 * k + k * k)
            b[0] += 1
            for i in range(k):
                b[1 + i] += x[i]
                b[1 + k + k * k + i] += x[i] * y
                for j in range(k):
                    b[1 + k + i * k + j] += x[i] * x[j]
        out.append(([(t, *v) for t, v in per_twin.items()], list(per_class.items())))
    return out


def solve(matrix, rhs):
    """Gaussian elimination with partial pivoting."""
    k = len(rhs)
    rows = [list(matrix[i]) + [rhs[i]] for i in range(k)]
    for col in range(k):
        pivot = max(range(col, k), key=lambda i: abs(rows[i][col]))
        if abs(rows[pivot][col]) < 1e-12:
            raise ValueError("singular design")
        rows[col], rows[pivot] = rows[pivot], rows[col]
        for i in range(col + 1, k):
            f = rows[i][col] / rows[col][col]
            rows[i] = [a - f * b for a, b in zip(rows[i], rows[col])]
    out = [0.0] * k
    for i in reversed(range(k)):
        out[i] = (rows[i][k] - sum(rows[i][j] * out[j] for j in range(i + 1, k))) / rows[i][i]
    return out


def fit(stats, weights, klass, k):
    """{"pooled" or class: slopes}: y centred within twin, one intercept per class (t1642.fit with k slopes)."""
    twin = [[0] * (2 + k) for _ in klass]
    group = {}
    for (per_twin, per_class), m in zip(stats, weights):
        if not m:
            continue
        for row in per_twin:
            a = twin[row[0]]
            for i in range(2 + k):
                a[i] += m * row[1 + i]
        for g, values in per_class:
            b = group.get(g)
            if b is None:
                b = group[g] = [0.0] * len(values)
            for i, v in enumerate(values):
                b[i] += m * v
    centre = {g: [0.0] * k for g in group}
    for t, a in enumerate(twin):
        if a[0]:
            for i in range(k):
                centre[klass[t]][i] += a[1] / a[0] * a[2 + i]
    out = {}
    pooled, pooled_rhs = [[0.0] * k for _ in range(k)], [0.0] * k
    for g in CLASSES:
        if g not in group:
            continue
        b = group[g]
        n, sx = b[0], b[1:1 + k]
        matrix = [[b[1 + k + i * k + j] - sx[i] * sx[j] / n for j in range(k)] for i in range(k)]
        rhs = [b[1 + k + k * k + i] - centre[g][i] for i in range(k)]
        pooled = [[p + q for p, q in zip(u, v)] for u, v in zip(pooled, matrix)]
        pooled_rhs = [p + q for p, q in zip(pooled_rhs, rhs)]
        out[g] = solve(matrix, rhs)
    out["pooled"] = solve(pooled, pooled_rhs)
    return out


def estimate(rows, klass, bootstraps=BOOTSTRAPS):
    """{"pooled" or class: n, b and 95% interval for r, c and g}, resampling pages."""
    stats = cells(rows, klass)
    n = len(stats)
    point = fit(stats, [1] * n, klass, len(VARS))
    draws = {key: [[] for _ in VARS] for key in point}
    rnd = random.Random(SEED)
    for _ in range(bootstraps):
        weights = [0] * n
        for _ in range(n):
            weights[rnd.randrange(n)] += 1
        for key, slopes in fit(stats, weights, klass, len(VARS)).items():
            for i, b in enumerate(slopes):
                draws[key][i].append(b)
    out = {}
    for key, slopes in point.items():
        if any(len(d) != bootstraps for d in draws[key]):
            raise ValueError(f"{key}: missing from a resample")
        row = {"n": sum(key in ("pooled", klass[r[0]]) for page in rows for r in page)}
        for var, b, d in zip(VARS, slopes, draws[key]):
            row[f"b_{var}"] = b
            row[f"{var}_low"], row[f"{var}_high"] = t1642.interval(d)
        out[key] = row
    return out


def inverse(matrix):
    k = len(matrix)
    columns = [solve(matrix, [float(i == j) for i in range(k)]) for j in range(k)]
    return [[columns[j][i] for j in range(k)] for i in range(k)]


def means(flat, key, k):
    sums = {}
    for row in flat:
        s = sums.setdefault(key(row), [0] + [0.0] * k)
        s[0] += 1
        for i in range(k):
            s[1 + i] += row[2 + i]
    return {name: [v / s[0] for v in s[1:]] for name, s in sums.items()}


def design_se(rows, klass):
    """Standard error of each slope from the positions and each twin's A and B counts."""
    flat = [row for page in rows for row in page]
    k = len(flat[0]) - 2
    counts = {}
    for row in flat:
        c = counts.setdefault(row[0], [0, 0])
        c[0] += 1
        c[1] += row[1]
    by_class = means(flat, lambda row: klass[row[0]], k)
    by_twin = means(flat, lambda row: row[0], k)
    bread = [[0.0] * k for _ in range(k)]
    meat = [[0.0] * k for _ in range(k)]
    for row in flat:
        n, a = counts[row[0]]
        variance = a * (n - a) / (n * n)
        u = [row[2 + i] - by_class[klass[row[0]]][i] for i in range(k)]
        v = [row[2 + i] - by_twin[row[0]][i] for i in range(k)]
        for i in range(k):
            for j in range(k):
                bread[i][j] += u[i] * u[j]
                meat[i][j] += variance * v[i] * v[j]
    inv = inverse(bread)
    return [math.sqrt(sum(inv[i][a] * meat[a][b] * inv[b][i] for a in range(k) for b in range(k)))
            for i in range(k)], bread


def phi(x):
    return (1 + math.erf(x / math.sqrt(2))) / 2


def power_of(se):
    return phi(PLANT / se - 1.96) + phi(-PLANT / se - 1.96)


def committed_twins(name):
    """T1642's committed pair lists, unchanged."""
    stored = json.loads((ROOT / "results" / "t1642" / "pairs.json").read_text())[name]["pairs"]
    lists = {g: [(a, b) for a, b, _, _ in stored[g]] for g in CLASSES}
    return t1642.twin_list(lists)


def informative(rows, twins):
    """Twin pairs per glyph pair with both forms in the sample."""
    forms = {}
    for page in rows:
        for row in page:
            forms.setdefault(row[0], set()).add(row[1])
    return {g: sum(twins[t][0] == g and len(found) == 2 for t, found in forms.items()) for g in CLASSES}


def calibration(dl):
    """T1642's bootstrap standard error of b_c over the design formula on T1642's own sample."""
    paras = t1642.sample(t1642.read(dl, "GC2a"))
    twins = committed_twins("GC2a")
    se = design_se(t1642.rows_of(paras, twins), [g for g, _, _ in twins])[0][1]
    row = json.loads((ROOT / "results" / "t1642" / "score.json").read_text())["GC2a"]["main"]["all"]["pooled"]
    observed = (row["c_high"] - row["c_low"]) / (2 * 1.96)
    return {"design_se_b_c": se, "bootstrap_se_b_c": observed, "factor": observed / se}


def run_power(dl, out):
    cal = calibration(dl)
    data = {"calibration": cal, "files": {}}
    for name in FILES:
        paras = t1642.read(dl, name)
        pages = pages_of(paras)
        twins = committed_twins(name)
        klass = [g for g, _, _ in twins]
        rows = rows_of(pages, twins)
        se, bread = design_se(rows, klass)
        row = {"pages": len(pages),
               "paragraphs": sum(len(p[2]) for p in pages),
               "scored_paragraphs": sum(len(t1642.sample(p[2])) for p in pages),
               "rows": sum(len(p) for p in rows),
               "informative_twins": informative(rows, twins),
               "correlation_c_g": bread[1][2] / math.sqrt(bread[1][1] * bread[2][2])}
        for var, value in zip(VARS, se):
            row[f"design_se_{var}"] = value
            row[f"se_{var}"] = value * cal["factor"]
            row[f"power_{var}"] = power_of(value * cal["factor"])
            row[f"power_{var}_uncalibrated"] = power_of(value)
        data["files"][name] = row
    deciding = data["files"]["GC2a"]
    data["enough_twins"] = all(v >= MIN_PAIRS for v in deciding["informative_twins"].values())
    data["gate"] = all(deciding[f"power_{v}"] >= POWER_BAR for v in ("c", "g"))
    t1600.dump(out, "power.json", data)
    md = ["# T1647 power precheck", "", "Positions and each twin's A and B counts only. No slope is fitted on "
          "the manuscript.", "",
          f"Calibration on T1642: design SE of b_c {cal['design_se_b_c']:.5f}, bootstrap SE "
          f"{cal['bootstrap_se_b_c']:.5f}, factor {cal['factor']:.3f}.", "",
          "| Value | GC2a (decides) | IT2a |", "|---|---:|---:|"]
    shown = (("Pages", "pages", "{:,}"), ("Paragraphs on them", "paragraphs", "{:,}"),
             ("Paragraphs of 3 or more lines", "scored_paragraphs", "{:,}"), ("Twin rows", "rows", "{:,}"),
             ("Correlation of c and g", "correlation_c_g", "{:.3f}"),
             ("Design SE of b_c", "design_se_c", "{:.5f}"), ("Design SE of b_g", "design_se_g", "{:.5f}"),
             ("Forecast SE of b_c", "se_c", "{:.5f}"), ("Forecast SE of b_g", "se_g", "{:.5f}"),
             ("Power for +.055 in c", "power_c", "{:.3f}"), ("Power for +.055 in g", "power_g", "{:.3f}"),
             ("Power in c, factor left out", "power_c_uncalibrated", "{:.3f}"),
             ("Power in g, factor left out", "power_g_uncalibrated", "{:.3f}"))
    for label, key, form in shown:
        md.append(f"| {label} | " + " | ".join(form.format(data["files"][n][key]) for n in FILES) + " |")
    md.append("| Twin pairs with both forms (ch/sh, o/qo, t/k) | " + " | ".join(
        ", ".join(str(data["files"][n]["informative_twins"][g]) for g in CLASSES) for n in FILES) + " |")
    md += ["", f"Gate (both GC2a powers at least {POWER_BAR:.2f}): "
           f"**{'passes' if data['gate'] else 'control-failed'}**."]
    (out / "power.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def copy_of(pages, seed):
    """Words shuffled within lines, lines within paragraphs, paragraphs within pages."""
    paras = iter(t1642.copy_of([p for _, _, found in pages for p in found], seed))
    rnd = random.Random(f"{seed}:paragraphs")
    out = []
    for page, language, found in pages:
        new = [next(paras) for _ in found]
        rnd.shuffle(new)
        out.append((page, language, new))
    return out


def plant(rows, var, delta, seed):
    """t1642.plant on c or g."""
    at = {"c": 3, "g": 4}[var]
    proxy = [[[row[0], row[1], row[2], row[at]] for row in page] for page in rows]
    t1642.plant(proxy, "c", delta, seed)
    for page, made in zip(rows, proxy):
        for row, new in zip(page, made):
            row[1] = new[1]
    return rows


def excludes_zero(row, var):
    return t1642.excludes_zero(row[f"{var}_low"], row[f"{var}_high"])


def run_control(dl, out):
    power = json.loads((out / "power.json").read_text())
    if not power["gate"]:
        raise SystemExit("control-failed at the power precheck: no fit is run")
    pages = pages_of(t1642.read(dl, "GC2a"))
    twins = committed_twins("GC2a")
    klass = [g for g, _, _ in twins]
    arms = {}
    for arm, var in ARMS:
        draws = []
        for k in range(COPIES):
            seed = f"{SEED}:{arm}:{k}"
            rows = rows_of(copy_of(pages, seed), twins)
            if var:
                plant(rows, var, PLANT, seed + ":plant")
            row = estimate(rows, klass)["pooled"]
            row["excludes_c"], row["excludes_g"] = excludes_zero(row, "c"), excludes_zero(row, "g")
            if var:
                other = "g" if var == "c" else "c"
                row["passes"] = row[f"excludes_{var}"] and not row[f"excludes_{other}"]
            draws.append(row)
            print(f"{arm} {k}: b_c {row['b_c']:+.4f} b_g {row['b_g']:+.4f}", flush=True)
        arms[arm] = {"var": var, "draws": draws,
                     **{f"mean_b_{v}": sum(d[f"b_{v}"] for d in draws) / COPIES for v in VARS},
                     **{f"excludes_{v}": sum(d[f"excludes_{v}"] for d in draws) for v in ("c", "g")}}
        if var:
            arms[arm]["passes"] = sum(d["passes"] for d in draws)
    gate = arms["planted_c"]["passes"] >= BAR and arms["planted_g"]["passes"] >= BAR
    t1600.dump(out, "control.json", {"gate": gate, "outcome": "passes" if gate else "control-failed", "arms": arms})
    md = ["# T1647 control", "", "GC2a copies shuffled within lines, lines within paragraphs and paragraphs "
          "within pages, then planted. Counts are of 20 copies.", "",
          "| Arm | Mean b_c | Mean b_g | b_c excludes 0 | b_g excludes 0 | Copies that pass | Bar | Result |",
          "|---|---:|---:|---:|---:|---:|---:|---|"]
    for arm, var in ARMS:
        a = arms[arm]
        tail = (f"{a['passes']} | {BAR} | {'passes' if a['passes'] >= BAR else '**fails**'}" if var
                else "- | - | not deciding")
        md.append(f"| {arm} | {a['mean_b_c']:+.4f} | {a['mean_b_g']:+.4f} | {a['excludes_c']} | "
                  f"{a['excludes_g']} | {tail} |")
    md += ["", f"Gate: **{'passes' if gate else 'control-failed'}**."]
    for arm, _ in ARMS:
        md += ["", f"## {arm}", "", "| Copy | b_c | b_c interval | b_g | b_g interval |", "|---:|---:|---|---:|---|"]
        md += [f"| {k} | {d['b_c']:+.4f} | {d['c_low']:+.4f} to {d['c_high']:+.4f} | {d['b_g']:+.4f} | "
               f"{d['g_low']:+.4f} to {d['g_high']:+.4f} |" for k, d in enumerate(arms[arm]["draws"])]
    (out / "control.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def verdict(row):
    c_up, g_up = row["c_low"] > 0, row["g_low"] > 0
    if c_up and not excludes_zero(row, "g"):
        return "supported"
    if g_up and not excludes_zero(row, "c"):
        return "refuted"
    return "mixed"


def table(result, title):
    md = [f"## {title}", "", "| Group | Fit | Rows | b_r | b_c | b_c interval | b_g | b_g interval |",
          "|---|---|---:|---:|---:|---|---:|---|"]
    for group, rows in result.items():
        for key, r in rows.items():
            md.append(f"| {group} | {LABEL.get(key, key)} | {r['n']:,} | {r['b_r']:+.4f} | {r['b_c']:+.4f} | "
                      f"{r['c_low']:+.4f} to {r['c_high']:+.4f} | {r['b_g']:+.4f} | "
                      f"{r['g_low']:+.4f} to {r['g_high']:+.4f} |")
    return md + [""]


def run_score(dl, out):
    control = json.loads((out / "control.json").read_text())
    if not control["gate"]:
        raise SystemExit(f"{control['outcome']}: the manuscript is not scored")
    power = json.loads((out / "power.json").read_text())
    data = {}
    for name in FILES:
        pages = pages_of(t1642.read(dl, name))
        twins = committed_twins(name)
        klass = [g for g, _, _ in twins]
        parts = {"all": pages, "Currier A": [p for p in pages if p[1] == "A"],
                 "Currier B": [p for p in pages if p[1] == "B"]}
        data[name] = {"all lines": {k: estimate(rows_of(v, twins), klass) for k, v in parts.items()},
                      "without first lines": {k: estimate(rows_of(v, twins, skip_first=True), klass)
                                              for k, v in parts.items()}}
    decides = data["GC2a"]["all lines"]["all"]["pooled"]
    data["verdict"] = verdict(decides) if power["enough_twins"] else "undecided"
    t1600.dump(out, "score.json", data)
    md = ["# T1647 score", "", f"Verdict: **{data['verdict']}** (GC2a, all lines, pooled).", ""]
    for name in FILES:
        role = "deciding row: all, pooled" if name == "GC2a" else "exploratory"
        md += table(data[name]["all lines"], f"{name} ({role})")
        md += table(data[name]["without first lines"], f"{name}, without paragraph first lines (not deciding)")
    (out / "score.md").write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")


def check():
    toy = ["<f1r>      <! $L=A>",
           "<f1r.1,@P0>  <%>ol.chy.qo?.shy.ol", "<f1r.2,*P0>  daiin.ol", "<f1r.3,+P0>  ol.chy.shy.ol<$>",
           "<f1r.4,@P0>  <%>daiin.ol<$>",
           "<f1r.5,@P0>  <%>ol.shy.chy.ol", "<f1r.6,+P0>  daiin.ol", "<f1r.7,+P0>  daiin.ol<$>",
           "<f2r>      <! $L=B>",
           "<f2r.1,@P0>  <%>ol.chy.shy.ol", "<f2r.2,+P0>  daiin.ol", "<f2r.3,+P0>  daiin.ol<$>"]
    paras = t1642.load(toy, None)
    pages = pages_of(paras)
    assert [(p, lang, len(f)) for p, lang, f in pages] == [("f1r", "A", 3)]
    totals = [glyph_count(p) for p in pages[0][2]]
    twins = [("ch", "chy", "shy")]
    rows = rows_of(pages, twins)[0]
    assert len(rows) == 6
    assert [r[:4] for r in rows[:4]] == [r for r in t1642.rows_of(pages[0][2][:1], twins)[0]]
    assert rows[0][4] == 2 / sum(totals) and rows[4][4] == (totals[0] + totals[1] + 2) / sum(totals), rows
    assert rows[4][3] == 2 / totals[2]
    assert len(rows_of(pages, twins, skip_first=True)[0]) == 2
    rnd = random.Random(0)
    twins = [("ch", "a", "b"), ("ch", "c", "d"), ("o", "e", "f")]
    klass = [g for g, _, _ in twins]
    made = [[[t, int(rnd.random() < 0.2 + 0.15 * t + 0.1 * r + 0.3 * c + 0.2 * g), r, c, g]
             for t, r, c, g in ((rnd.randrange(3), rnd.random(), rnd.random(), rnd.random()) for _ in range(40))]
            for _ in range(100)]
    two = [[row[:4] for row in page] for page in made]
    old = t1642.fit(t1642.cells(two, klass), [2] * 100, klass)
    new = fit(cells(two, klass), [2] * 100, klass, 2)
    assert all(abs(a - b) < 1e-9 for key in old for a, b in zip(old[key], new[key])), (old, new)
    flat = [row for page in made for row in page]
    by_class, by_twin = means(flat, lambda r: klass[r[0]], 3), means(flat, lambda r: r[0], 3)
    share = {t: sum(r[1] for r in flat if r[0] == t) / sum(r[0] == t for r in flat) for t in by_twin}
    x = [[r[2 + i] - by_class[klass[r[0]]][i] for i in range(3)] for r in flat]
    y = [r[1] - share[r[0]] for r in flat]
    direct = solve([[sum(a[i] * a[j] for a in x) for j in range(3)] for i in range(3)],
                   [sum(a[i] * v for a, v in zip(x, y)) for i in range(3)])
    got = fit(cells(made, klass), [1] * 100, klass, 3)["pooled"]
    assert all(abs(a - b) < 1e-9 for a, b in zip(got, direct)), (got, direct)
    matrix = [[4.0, 1.0, 0.5], [1.0, 3.0, 0.2], [0.5, 0.2, 2.0]]
    inv = inverse(matrix)
    assert all(abs(sum(matrix[i][a] * inv[a][j] for a in range(3)) - (i == j)) < 1e-12
               for i in range(3) for j in range(3))
    big = [[[0, int(rnd.random() < 0.5), rnd.random(), rnd.random(), rnd.random()] for _ in range(100000)]]
    slopes = fit(cells(plant(big, "g", 0.2, "s"), ["ch"]), [1], ["ch"], 3)["pooled"]
    assert abs(slopes[2] - 0.2) < 0.02 and abs(slopes[1]) < 0.02, slopes
    se = design_se(big, ["ch"])[0]
    assert all(abs(s - math.sqrt(0.25 / (100000 / 12))) < 2e-4 for s in se), se
    copy = copy_of(pages, "s")
    assert sorted(glyph_count(p) for p in copy[0][2]) == sorted(totals)
    assert sorted(r[0:2] for r in rows_of(copy, [("ch", "chy", "shy")])[0]) == sorted(r[0:2] for r in rows_of(pages, [("ch", "chy", "shy")])[0])
    assert abs(power_of(PLANT / 3.2416) - 0.90) < 1e-3
    row = {"c_low": 0.01, "c_high": 0.05, "g_low": -0.02, "g_high": 0.02}
    assert verdict(row) == "supported"
    assert verdict({"c_low": -0.02, "c_high": 0.02, "g_low": 0.01, "g_high": 0.05}) == "refuted"
    assert verdict({**row, "g_low": 0.01}) == "mixed"
    assert verdict({**row, "c_low": -0.01}) == "mixed"
    assert verdict({**row, "c_low": -0.05, "c_high": -0.01}) == "mixed"
    print("check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1647"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, dl = args
    out.mkdir(parents=True, exist_ok=True)
    {"power": run_power, "control": run_control, "score": run_score}[phase](dl, out)


if __name__ == "__main__":
    main()
