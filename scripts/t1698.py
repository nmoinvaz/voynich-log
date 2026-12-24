"""T1698: does the run-length choice build up through the paragraph? Method: results/t1698/plan.md.

Usage: t1698.py check | counts DL | forecast DL | control DL | score DL  [--out DIR]
"""
import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1647  # noqa: E402

t1642, t1600 = t1647.t1642, t1647.t1600

SEED, BOOTSTRAPS, PLANT, BAND = 1698, 2000, 0.07, 0.035
COPIES, BAR, FORECAST_COPIES, POWER_BAR, NULL_BAR = 20, 18, 60, 0.97, 0.80
MIN_PAIRS = 5
KEYS, NAMES = ("e", "i"), ("GC2a", "IT2a")
PAIRS = ROOT / "results" / "t1698" / "t1639_pairs.json"
PAIRS_SHA = "44fddeafb9db5c3e6ba92f32096d1d5c5add9828f2a3d1e06c08edd74cb19dcb"
Z97 = 1.8807936081512509

t1642.CLASSES = t1647.CLASSES = KEYS
t1642.LABEL = t1647.LABEL = {"e": "e runs", "i": "i runs"}
t1647.SEED = SEED
t1647.estimate.__defaults__ = (BOOTSTRAPS,)


def lower_priority():
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)


def pairs_data():
    raw = PAIRS.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != PAIRS_SHA:
        raise ValueError("t1639_pairs.json is not T1639's committed file")
    return json.loads(raw)


def committed_twins(name):
    """T1639's twin lists for the file, the longer form first (the A form): 12 e then 9 i."""
    stored = pairs_data()[name]["classes"]
    return t1642.twin_list({g: [(a, b) for a, b, _, _ in stored[g]] for g in KEYS})


t1647.committed_twins = committed_twins


def without_shared(twins):
    """T1679's reading: a twin whose shorter form is also the longer form of another twin is left out."""
    longer = {a for _, a, _ in twins}
    return [t for t in twins if t[2] not in longer]


def band_of(row):
    return row["c_low"] >= -BAND and row["c_high"] <= BAND


def judge(row, planted):
    """planted: the interval must lie above 0; unplanted: it is counted if it lies within the band."""
    row["above"] = row["c_low"] > 0
    row["excludes"] = t1647.excludes_zero(row, "c")
    row["within_band"] = band_of(row)
    row["passes"] = row["above"] if planted else row["within_band"]
    return row


def copies_of(pages, twins, arm, count, planted, label):
    klass = [g for g, _, _ in twins]
    draws = []
    for k in range(count):
        seed = f"{SEED}:{arm}:{k}"
        rows = t1647.rows_of(t1647.copy_of(pages, seed), twins)
        if planted:
            t1647.plant(rows, "c", PLANT, seed + ":plant")
        row = judge(t1647.estimate(rows, klass)["pooled"], planted)
        draws.append(row)
        print(f"{label} {k}: b_c {row['b_c']:+.4f} ({row['c_low']:+.4f} to {row['c_high']:+.4f})", flush=True)
    return draws


def summary(draws):
    n = len(draws)
    half = [(d["c_high"] - d["c_low"]) / 2 for d in draws]
    return {"copies": n, "mean_b_c": sum(d["b_c"] for d in draws) / n,
            "above_0": sum(d["above"] for d in draws), "excludes_0": sum(d["excludes"] for d in draws),
            "within_band": sum(d["within_band"] for d in draws), "mean_half_width": sum(half) / n}


def pages_and_twins(dl):
    pages = t1647.pages_of(t1642.read(dl, "GC2a"))
    return pages, committed_twins("GC2a")


def quantiles(values):
    values = sorted(values)
    pick = lambda q: values[min(len(values) - 1, int(q * len(values)))]
    return {"min": values[0], "q25": pick(.25), "median": pick(.5), "q75": pick(.75), "max": values[-1]}


def run_counts(dl, out):
    data, md = {}, ["# T1698 counts", "",
                    "Token counts, page and paragraph sizes only. No slope is computed, and no position is used.", ""]
    for name in NAMES:
        paras = t1642.read(dl, name)
        twins = committed_twins(name)
        counts = t1642.mid_counts(paras)
        stored = pairs_data()[name]["classes"]
        for g in KEYS:
            for a, b, na, nb in stored[g]:
                if (counts[a], counts[b]) != (na, nb):
                    raise ValueError(f"{name}: {a}/{b} counts differ from T1639's")
        pages = t1647.pages_of(paras)
        rows = t1647.rows_of(pages, twins)
        per_twin = [[0, 0] for _ in twins]
        for page in rows:
            for row in page:
                per_twin[row[0]][row[1]] += 1
        scored = [p for _, _, found in pages for p in t1642.sample(found)]
        data[name] = {
            "paragraphs": len(paras), "paragraphs_3_lines": len(t1642.sample(paras)),
            "pages": len(pages), "paragraphs_on_pages": sum(len(p[2]) for p in pages),
            "scored_paragraphs": len(scored), "twin_rows": sum(len(p) for p in rows),
            "informative_twins": t1647.informative(rows, twins),
            "pages_with_rows": sum(1 for p in rows if p),
            "language_pages": {k: sum(1 for p in pages if p[1] == k) for k in sorted({p[1] for p in pages})},
            "lines_per_paragraph": quantiles([len(p[2]) for p in scored]),
            "glyphs_per_paragraph": quantiles([t1647.glyph_count(p) for p in scored]),
            "twins": [[g, a, b, na, nb] for (g, a, b), (nb, na) in zip(twins, per_twin)]}
        d = data[name]
        md += [f"## {name}" + (" (decides)" if name == "GC2a" else " (exploratory)"), "",
               "| Value | Count |", "|---|---:|",
               f"| Paragraphs, all | {d['paragraphs']:,} |",
               f"| Paragraphs of 3 or more lines | {d['paragraphs_3_lines']:,} |",
               f"| Pages with 2 or more such paragraphs | {d['pages']:,} |",
               f"| Paragraphs scored on those pages | {d['scored_paragraphs']:,} |",
               f"| Pages with at least one twin row | {d['pages_with_rows']:,} |",
               f"| Twin rows | {d['twin_rows']:,} |",
               f"| Twins with both forms, e / i | {d['informative_twins']['e']} / {d['informative_twins']['i']} |",
               "", "| Per scored paragraph | Min | Q25 | Median | Q75 | Max |", "|---|---:|---:|---:|---:|---:|"]
        for label, key in (("Lines", "lines_per_paragraph"), ("Glyphs", "glyphs_per_paragraph")):
            q = d[key]
            md.append(f"| {label} | {q['min']} | {q['q25']} | {q['median']} | {q['q75']} | {q['max']} |")
        md += ["", "| Class | Longer (A) | Shorter (B) | A rows | B rows |", "|---|---|---|---:|---:|"]
        md += [f"| {g} | `{a}` | `{b}` | {na} | {nb} |" for g, a, b, na, nb in d["twins"]]
        md.append("")
    t1600.dump(out, "counts.json", data)
    (out / "counts.md").write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")
    print("\n".join(md))


def run_forecast(dl, out):
    counts = json.loads((out / "counts.json").read_text())
    enough = all(v >= MIN_PAIRS for v in counts["GC2a"]["informative_twins"].values())
    pages, twins = pages_and_twins(dl)
    planted = copies_of(pages, twins, "forecast_planted", FORECAST_COPIES, True, "forecast planted")
    null = copies_of(pages, twins, "forecast_null", FORECAST_COPIES, False, "forecast null")
    p, n = summary(planted), summary(null)
    p_share, n_share = p["above_0"] / FORECAST_COPIES, n["within_band"] / FORECAST_COPIES
    se = p["mean_half_width"] / 1.96
    data = {"plant": PLANT, "band": BAND, "copies": FORECAST_COPIES, "bootstraps": BOOTSTRAPS,
            "enough_twins": enough, "planted": {**p, "share_above_0": p_share, "draws": planted},
            "null": {**n, "share_within_band": n_share, "draws": null},
            "se_b_c": se, "size_for_97": (1.96 + Z97) * se,
            "go": p_share >= POWER_BAR, "refute_allowed": n_share >= NULL_BAR}
    t1600.dump(out, "forecast.json", data)
    md = ["# T1698 forecast", "",
          f"{FORECAST_COPIES} planted and {FORECAST_COPIES} unplanted copies of GC2a, shuffled within lines, "
          "lines within paragraphs and paragraphs within pages. Slopes are fitted on copies only.", "",
          "| Item | Value | Bar |", "|---|---:|---:|",
          f"| Planted (+{PLANT}) copies with b_c interval above 0 | {p['above_0']} of {FORECAST_COPIES} "
          f"({p_share:.4f}) | at least {POWER_BAR} |",
          f"| Mean b_c of planted copies | {p['mean_b_c']:+.4f} | |",
          f"| Unplanted copies with interval within +/-{BAND} | {n['within_band']} of {FORECAST_COPIES} "
          f"({n_share:.4f}) | at least {NULL_BAR} for refuted |",
          f"| Unplanted copies with interval excluding 0 | {n['excludes_0']} of {FORECAST_COPIES} | |",
          f"| Mean b_c of unplanted copies | {n['mean_b_c']:+.4f} | |",
          f"| SE of b_c (mean planted half-width / 1.96) | {se:.5f} | |",
          f"| Plant that would give 97% per copy | {data['size_for_97']:.4f} | |",
          f"| Enough twin pairs in each class | {'yes' if enough else 'no'} | |",
          f"| Go on | {'yes' if data['go'] else 'no: control-failed'} | |",
          f"| Refuted allowed | {'yes' if data['refute_allowed'] else 'no: undecided in its place'} | |"]
    (out / "forecast.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


def run_control(dl, out):
    forecast = json.loads((out / "forecast.json").read_text())
    if not forecast["go"]:
        raise SystemExit("control-failed at the forecast: the plant would need "
                         f"{forecast['size_for_97']:.4f}; no control is run")
    pages, twins = pages_and_twins(dl)
    planted = copies_of(pages, twins, "planted", COPIES, True, "planted")
    null = copies_of(pages, twins, "null", COPIES, False, "null")
    p, n = summary(planted), summary(null)
    gate = p["above_0"] >= BAR
    data = {"gate": gate, "outcome": "passes" if gate else "control-failed", "planted": {**p, "draws": planted},
            "null": {**n, "draws": null}}
    t1600.dump(out, "control.json", data)
    md = ["# T1698 control", "", f"{COPIES} copies of GC2a shuffled within lines, lines within paragraphs and "
          f"paragraphs within pages, planted at +{PLANT} in c, and {COPIES} unplanted. Seeds start `{SEED}:`.", "",
          "| Arm | Mean b_c | Interval above 0 | Interval excludes 0 | Interval within "
          f"+/-{BAND} | Bar | Result |", "|---|---:|---:|---:|---:|---:|---|",
          f"| planted | {p['mean_b_c']:+.4f} | {p['above_0']} | {p['excludes_0']} | {p['within_band']} | {BAR} | "
          f"{'passes' if gate else '**fails**'} |",
          f"| unplanted (not deciding) | {n['mean_b_c']:+.4f} | {n['above_0']} | {n['excludes_0']} | "
          f"{n['within_band']} | - | not deciding |", "", f"Gate: **{'passes' if gate else 'control-failed'}**."]
    for arm in ("planted", "null"):
        md += ["", f"## {arm}", "", "| Copy | b_c | b_c interval |", "|---:|---:|---|"]
        md += [f"| {k} | {d['b_c']:+.4f} | {d['c_low']:+.4f} to {d['c_high']:+.4f} |"
               for k, d in enumerate(data[arm]["draws"])]
    (out / "control.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md[:8]))


def verdict(row, enough, refute_allowed):
    if not enough:
        return "undecided"
    if t1647.excludes_zero(row, "c"):
        return "supported"
    if band_of(row):
        return "refuted" if refute_allowed else "undecided"
    return "mixed"


def table(result, title):
    md = [f"## {title}", "", "| Group | Fit | Rows | b_r | b_c | b_c interval | b_g | b_g interval |",
          "|---|---|---:|---:|---:|---|---:|---|"]
    for group, rows in result.items():
        for key, r in rows.items():
            md.append(f"| {group} | {t1642.LABEL.get(key, key)} | {r['n']:,} | {r['b_r']:+.4f} | {r['b_c']:+.4f} | "
                      f"{r['c_low']:+.4f} to {r['c_high']:+.4f} | {r['b_g']:+.4f} | "
                      f"{r['g_low']:+.4f} to {r['g_high']:+.4f} |")
    return md + [""]


def run_score(dl, out):
    control = json.loads((out / "control.json").read_text())
    if not control["gate"]:
        raise SystemExit(f"{control['outcome']}: the manuscript is not scored")
    forecast = json.loads((out / "forecast.json").read_text())
    data = {}
    for name in NAMES:
        pages = t1647.pages_of(t1642.read(dl, name))
        twins = committed_twins(name)
        klass = [g for g, _, _ in twins]
        parts = {"all": pages, "Currier A": [p for p in pages if p[1] == "A"],
                 "Currier B": [p for p in pages if p[1] == "B"]}
        data[name] = {"all lines": {k: t1647.estimate(t1647.rows_of(v, twins), klass) for k, v in parts.items()},
                      "without first lines": {k: t1647.estimate(t1647.rows_of(v, twins, skip_first=True), klass)
                                              for k, v in parts.items()}}
        if name == "GC2a":
            fewer = without_shared(twins)
            data[name]["without the shared twin"] = {
                "all": t1647.estimate(t1647.rows_of(pages, fewer), [g for g, _, _ in fewer])}
            data[name]["twins_without_shared"] = len(fewer)
    decides = data["GC2a"]["all lines"]["all"]["pooled"]
    data["verdict"] = verdict(decides, forecast["enough_twins"], forecast["refute_allowed"])
    t1600.dump(out, "score.json", data)
    md = ["# T1698 score", "", f"Verdict: **{data['verdict']}** (GC2a, all lines, pooled b_c).", ""]
    for name in NAMES:
        role = "deciding row: all, pooled" if name == "GC2a" else "exploratory"
        md += table(data[name]["all lines"], f"{name} ({role})")
        md += table(data[name]["without first lines"], f"{name}, without paragraph first lines (not deciding)")
    md += table(data["GC2a"]["without the shared twin"],
                f"GC2a, {data['GC2a']['twins_without_shared']} twins, no word in two twins (not deciding)")
    (out / "score.md").write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")
    print("\n".join(md[:4]))


def check():
    """T1647's own check runs apart (`t1647.py check`): it needs the glyph-pair classes patched out here."""
    import random
    rnd = random.Random(0)
    klass = ["e", "e", "i"]
    made = [[[t, int(rnd.random() < 0.2 + 0.1 * t + 0.3 * c), r, c, g]
             for t, r, c, g in ((rnd.randrange(3), rnd.random(), rnd.random(), rnd.random()) for _ in range(40))]
            for _ in range(100)]
    got = t1647.fit(t1647.cells(made, klass), [1] * 100, klass, 3)
    assert set(got) == {"e", "i", "pooled"} and 0.2 < got["pooled"][1] < 0.4, got
    twins = committed_twins("GC2a")
    assert [t[0] for t in twins] == ["e"] * 12 + ["i"] * 9 and twins[0] == ("e", "cheedy", "chedy")
    assert ("i", "aiin", "ain") in twins and ("i", "aiiin", "aiin") in twins
    assert len(committed_twins("IT2a")) == 21
    fewer = without_shared(twins)
    assert len(fewer) == 20 and ("i", "aiiin", "aiin") not in fewer and ("i", "aiin", "ain") in fewer
    lines = ["<f1r>      <! $L=A>",
             "<f1r.1,@P0>  <%>ol.aiin.aiin.ol.dy", "<f1r.2,*P0>  ol.ain.aiiin.aiin.dy", "<f1r.3,+P0>  ol.daiin.dain.ol<$>"]
    paras = t1642.load(lines, None)
    index = t1642.index_of([("i", "aiiin", "aiin"), ("i", "aiin", "ain")])
    assert sorted(index["aiin"]) == [(0, 0), (1, 1)] and index["ain"] == [(1, 0)]
    rows = t1642.rows_of(paras, [("i", "aiiin", "aiin"), ("i", "aiin", "ain")])[0]
    assert sorted(r[:2] for r in rows) == [[0, 0], [0, 0], [1, 1], [1, 1]], rows
    assert t1647.estimate.__defaults__ == (BOOTSTRAPS,) and t1647.SEED == SEED and t1642.CLASSES == KEYS
    wide, narrow = {"c_low": -0.05, "c_high": 0.02}, {"c_low": -0.03, "c_high": 0.03}
    assert verdict({"c_low": 0.01, "c_high": 0.09}, True, True) == "supported"
    assert verdict({"c_low": -0.09, "c_high": -0.01}, True, True) == "supported"
    assert verdict(narrow, True, True) == "refuted" and verdict(narrow, True, False) == "undecided"
    assert verdict({"c_low": -0.035, "c_high": 0.035}, True, True) == "refuted"
    assert verdict(wide, True, True) == "mixed" and verdict(narrow, False, True) == "undecided"
    assert judge({"b_c": .07, "c_low": .01, "c_high": .1, "g_low": 0, "g_high": 0}, True)["passes"]
    assert not judge({"b_c": .0, "c_low": -.01, "c_high": .1}, True)["passes"]
    assert judge({"b_c": .0, "c_low": -.03, "c_high": .03}, False)["passes"]
    assert abs((1 + math.erf(Z97 / math.sqrt(2))) / 2 - 0.97) < 1e-6
    print("t1698 check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1698"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    lower_priority()
    phase, dl = args
    out.mkdir(parents=True, exist_ok=True)
    {"counts": run_counts, "forecast": run_forecast, "control": run_control, "score": run_score}[phase](dl, out)


if __name__ == "__main__":
    main()
