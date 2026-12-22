"""T719. Item 2's two halves by hand, each gated on its own plant, with a bar scaled to the plant. Plan: results/t719/plan.md.

Usage: t719_halves.py REPO BIBLES SCRIPTS DL OUTDIR MODE [ARGS]
MODES:
  repro                      pooled item 2 equals T389's log (ZL3b) and T690's repro (IT2a)
  calib READING LANG HALF    tune the plant strength on pooled text: HALF mi (plant 1, mix) or same (plant 2, q)
  gate READING CELL[,CELL]   20 unplanted bases and both plants per hand, scaled bars, gate per half
  score READING CELL[,CELL]  the hand's real values against its scaled bars (run after order.txt is written)
  boot READING               page bootstrap of hand 3's same-glyph O/E minus hands 1 and 2's
  report                     tables and verdicts
Item 2 runs through t690_hands.item2_cell, which calls t389_panel's own T325 screen with T327's pairings, unchanged.
"""
import collections
import json
import math
import random
import sys
from pathlib import Path

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t690_hands as H  # noqa: E402
import t325_oddity_screen as T  # noqa: E402
import t389_panel as P  # noqa: E402
sys.argv = ARGS

READINGS = H.READINGS
CELLS = list(H.CELLS)
DECIDE = ("1", "2", "3")
FRESH, GATE_HITS, TOL = 20, 16, .10
NBOOT = 2000
T690 = HERE.parent / "results" / "t690"
NSEARCH = 10


def logged(reading):
    if reading == "ZL3b":
        return H.LOGGED_ZL
    return json.loads((T690 / "repro.json").read_text())["IT2a"]["item2"]


def pct(vals, p):
    """Percentile with linear interpolation between order statistics (numpy's default)."""
    v = sorted(vals)
    k = (len(v) - 1) * p / 100
    f = int(k)
    return v[f] + (v[min(f + 1, len(v) - 1)] - v[f]) * (k - f)


def pooled_ctx(repo, reading, lang):
    rows, hdr = H.load(repo, reading)
    ref = H.paras_of(rows, hdr, lang)
    return rows, hdr, ref, H.junction_table(ref), H.first_marginal(ref)


def plant(half, base, ctx, strength, seed):
    _, _, ref, tab, marg = ctx
    if half == "mi":
        return H.plant_table(base, tab, random.Random(seed + "t"), mix=strength)
    return H.plant_avoid(base, marg, strength, random.Random(seed + "a"))


def statname(half):
    return "mi_z" if half == "mi" else "same_z"


def repro(repo, out):
    res = {}
    for reading in READINGS:
        rows, hdr = H.load(repo, reading)
        pp = H.pooled(rows, hdr)
        r = {l: H.item2_cell(pp[l], l) for l in "AB"}
        res[reading] = r
    zl = res["ZL3b"]
    ok_zl = all(abs(zl[l][k] - H.LOGGED_ZL[l][k]) < 1e-9 for l in "AB" for k in H.LOGGED_ZL[l])
    t6 = json.loads((T690 / "repro.json").read_text())["IT2a"]["item2"]
    ok_it = all(abs(res["IT2a"][l][k] - t6[l][k]) < 1e-9 for l in "AB" for k in ("mi_z", "same_oe", "same_z", "n"))
    rows, hdr = H.load(repo, "ZL3b")
    pp = H.pooled(rows, hdr)
    i2 = P.item2(dict(P=pp, U={}))["res"]
    ok_fn = all(res["ZL3b"][l][k] == i2[l][k] for l in "AB" for k in ("mi_z", "same_oe", "same_z", "n"))
    res["checks"] = dict(zl_equals_t389_log=ok_zl, it2a_equals_t690_repro=ok_it, equals_t389_item2_function=ok_fn)
    (out / "repro.json").write_text(json.dumps(res, indent=1))
    print(res["checks"], flush=True)
    for reading in READINGS:
        print(reading, {l: {k: round(v, 3) for k, v in res[reading][l].items() if k != "pos"} for l in "AB"}, flush=True)
    if not all(res["checks"].values()):
        sys.exit("reproduction failed")


def calib(repo, reading, lang, half, out):
    ctx = pooled_ctx(repo, reading, lang)
    ref = ctx[2]
    lg = logged(reading)[lang]
    stat = statname(half)
    bases = [T.negative(ref, random.Random(f"719-cal-{reading}-{lang}-{i}").randrange(10 ** 9)) for i in range(FRESH)]
    base_vals = [H.item2_cell(b, lang)[stat] for b in bases]
    base_mean = sum(base_vals) / FRESH
    target = (base_mean + lg[stat]) / 2
    log = []

    def val(strength, n):
        vs = []
        for i in range(n):
            r = H.item2_cell(plant(half, bases[i], ctx, strength, f"719-cal-{reading}-{lang}-{i}"), lang)
            vs.append(r[stat])
        return sum(vs) / n, vs

    sign = 1 if half == "mi" else -1
    et = sign * (target - base_mean)
    s = .5 if half == "mi" else .5 * (1 - lg["same_oe"])
    pts = []

    def step(s, m, n):
        pts.append((s, max(sign * (m - base_mean), 1e-3)))
        if len(pts) < 2 or pts[-1][0] == pts[-2][0]:
            p = 2.0 if half == "mi" else 1.0
        else:
            p = min(4.0, max(.3, math.log(pts[-1][1] / pts[-2][1]) / math.log(pts[-1][0] / pts[-2][0])))
        return min(1.0, max(.005, pts[-1][0] * (et / pts[-1][1]) ** (1 / p)))

    for it in range(12):
        m, vs = val(s, NSEARCH)
        log.append(dict(strength=s, mean=m, n=NSEARCH))
        print(reading, lang, half, "search", round(s, 4), round(m, 3), "target", round(target, 3), flush=True)
        if abs(m - target) <= .03 * abs(target):
            break
        s = step(s, m, NSEARCH)
    pts.clear()
    for fin in range(5):
        m, vs = val(s, FRESH)
        log.append(dict(strength=s, mean=m, n=FRESH))
        print(reading, lang, half, "verify", round(s, 4), round(m, 3), "target", round(target, 3), flush=True)
        if abs(m - target) <= .05 * abs(target) or fin == 4:
            break
        s = step(s, m, FRESH)
    ok = abs(m - target) <= TOL * abs(target)
    rec = dict(reading=reading, lang=lang, half=half, stat=stat, logged=lg[stat], base_mean=base_mean, target=target, strength=s,
               planted_mean=m, planted_sd=(sum((v - m) ** 2 for v in vs) / (FRESH - 1)) ** .5, within_10pct=ok, log=log,
               pooled_same_oe=lg["same_oe"])
    (out / f"calib_{reading}_{lang}_{half}.json").write_text(json.dumps(rec, indent=1))
    print("CALIB", json.dumps({k: rec[k] for k in ("reading", "lang", "half", "target", "strength", "planted_mean", "within_10pct")}), flush=True)
    if not ok:
        sys.exit("calibration failed")


def load_calib(out, reading, lang):
    return {h: json.loads((out / f"calib_{reading}_{lang}_{h}.json").read_text()) for h in ("mi", "same")}


def gate_cell(repo, reading, cell, out):
    _, lang = H.CELLS[cell]
    cal = load_calib(out, reading, lang)
    mix, q = cal["mi"]["strength"], cal["same"]["strength"]
    ctx = pooled_ctx(repo, reading, lang)
    rows, hdr = ctx[0], ctx[1]
    paras = H.paras_of(H.cell_rows(rows, hdr, cell), hdr, lang)
    rec = dict(reading=reading, cell=cell, lang=lang, paragraphs=len(paras), lines=H.lines_of(paras), words=H.words_of(paras),
               mix=mix, q=q, fresh=[])
    for i in range(FRESH):
        seed = f"690-{reading}-{cell}-{i}"
        base = T.negative(paras, random.Random(seed).randrange(10 ** 9))
        r0 = H.item2_cell(base, lang)
        r1 = H.item2_cell(plant("mi", base, ctx, mix, seed), lang)
        r2 = H.item2_cell(plant("same", base, ctx, q, seed), lang)
        rec["fresh"].append(dict(unplanted=r0, plant1=r1, plant2=r2))
        print(reading, cell, i, round(r0["mi_z"], 1), round(r1["mi_z"], 1), round(r0["same_z"], 1), round(r2["same_z"], 1), flush=True)
    un = [f["unplanted"] for f in rec["fresh"]]
    rec["bar_mi"] = pct([u["mi_z"] for u in un], 95)
    rec["bar_same"] = pct([u["same_z"] for u in un], 5)
    rec["hits_mi"] = sum(f["plant1"]["mi_z"] > rec["bar_mi"] for f in rec["fresh"])
    rec["hits_same"] = sum(f["plant2"]["same_z"] < rec["bar_same"] for f in rec["fresh"])
    rec["testable_mi"] = rec["hits_mi"] >= GATE_HITS
    rec["testable_same"] = rec["hits_same"] >= GATE_HITS
    rec["testable_item2"] = rec["testable_mi"] and rec["testable_same"]
    t6 = json.loads((T690 / f"gate_{reading}_{cell}.json").read_text())["fresh"]
    rec["unplanted_equals_t690"] = all(a["unplanted"] == b["unplanted"] for a, b in zip(rec["fresh"], t6))
    (out / f"gate_{reading}_{cell}.json").write_text(json.dumps(rec, indent=1))
    print("GATE", reading, cell, {k: rec[k] for k in ("bar_mi", "bar_same", "hits_mi", "hits_same", "unplanted_equals_t690")}, flush=True)


def score_cell(repo, reading, cell, out):
    gate = json.loads((out / f"gate_{reading}_{cell}.json").read_text())
    rows, hdr = H.load(repo, reading)
    _, lang = H.CELLS[cell]
    paras = H.paras_of(H.cell_rows(rows, hdr, cell), hdr, lang)
    v = H.item2_cell(paras, lang)
    old = json.loads((T690 / f"score_{reading}_{cell}.json").read_text())["item2"]
    rec = dict(reading=reading, cell=cell, lang=lang, lines=gate["lines"], words=gate["words"], value=v,
               bar_mi=gate["bar_mi"], bar_same=gate["bar_same"], hits_mi=gate["hits_mi"], hits_same=gate["hits_same"],
               testable_mi=gate["testable_mi"], testable_same=gate["testable_same"], testable_item2=gate["testable_item2"],
               present_mi=v["mi_z"] > gate["bar_mi"], present_same=v["same_z"] < gate["bar_same"],
               equals_t690=all(v[k] == old[k] for k in ("n", "mi_z", "same_oe", "same_z")))
    rec["present_item2"] = rec["present_mi"] and rec["present_same"]
    (out / f"score_{reading}_{cell}.json").write_text(json.dumps(rec, indent=1))
    print("SCORE", reading, cell, {k: rec[k] for k in ("present_mi", "present_same", "equals_t690")}, flush=True)


def same_oe_exact(paras):
    """O and E of L -> F same-glyph pairs under the null the screen estimates by permutation: second words permuted
    inside the line and place class, a word never paired with itself (the screen's swap rule, taken as a uniform
    permutation without self pairs). Exact expectation, no permutation noise."""
    feats, pr = T.pairings(paras)
    pr = pr["word i -> word i+1"]
    L, F = feats["L"], feats["F"]
    groups = collections.defaultdict(list)
    for a, b, s in pr:
        groups[s].append((a, b))
    O = E = 0.0
    for g in groups.values():
        o = sum(L[a] == F[b] for a, b in g)
        O += o
        if len(g) < 2:
            E += o
            continue
        cnt = collections.Counter(F[b] for _, b in g)
        bs = {b for _, b in g}
        for a, _ in g:
            self_slot = a in bs
            E += (cnt[L[a]] - (self_slot and F[a] == L[a])) / (len(g) - self_slot)
    return O, E


def boot(repo, reading, out):
    rows, hdr = H.load(repo, reading)
    cells = {}
    for c in DECIDE:
        _, lang = H.CELLS[c]
        paras = H.paras_of(H.cell_rows(rows, hdr, c), hdr, lang)
        byp = collections.defaultdict(list)
        for p in paras:
            byp[p["page"]].append(p)
        cells[c] = (paras, byp)
    obs = {}
    for c, (paras, byp) in cells.items():
        O, E = same_oe_exact(paras)
        obs[c] = dict(O=O, E=E, oe=O / E, pages=len(byp))
    rng = random.Random(f"719-boot-{reading}")
    draws = {c: [] for c in DECIDE}
    for _ in range(NBOOT):
        for c, (paras, byp) in cells.items():
            pages = sorted(byp)
            pick = [rng.choice(pages) for _ in pages]
            O, E = same_oe_exact([p for pg in pick for p in byp[pg]])
            draws[c].append((O, E))
    res = dict(reading=reading, obs=obs, draws=NBOOT)
    cmp = {}
    for name, f_obs, f_dr in (
            ("3 minus 1", lambda o: o["3"]["oe"] - o["1"]["oe"], lambda d: d["3"][0] / d["3"][1] - d["1"][0] / d["1"][1]),
            ("3 minus 2", lambda o: o["3"]["oe"] - o["2"]["oe"], lambda d: d["3"][0] / d["3"][1] - d["2"][0] / d["2"][1]),
            ("3 minus 1 and 2 pooled", lambda o: o["3"]["oe"] - (o["1"]["O"] + o["2"]["O"]) / (o["1"]["E"] + o["2"]["E"]),
             lambda d: d["3"][0] / d["3"][1] - (d["1"][0] + d["2"][0]) / (d["1"][1] + d["2"][1]))):
        diffs = sorted(f_dr({c: draws[c][i] for c in DECIDE}) for i in range(NBOOT))
        cmp[name] = dict(diff=f_obs(obs), lo=diffs[int(.025 * NBOOT)], hi=diffs[int(.975 * NBOOT) - 1],
                         frac_positive=sum(x > 0 for x in diffs) / NBOOT)
    res["cmp"] = cmp
    (out / f"boot_{reading}.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1), flush=True)


def call(rows):
    ok = {g: r for g, r in rows.items() if r["testable"]}
    if len(ok) < 2:
        return "untestable"
    pos = [g for g, r in ok.items() if r["present"]]
    if len(pos) == len(ok):
        return "shared"
    if len(pos) == 1:
        return "one hand's"
    return "mixed (none present)" if not pos else "mixed"


def report(out):
    md = ["# T719 · Item 2's halves by hand, each gated on its own plant\n"]
    verdicts = {}
    t690v = json.loads((T690 / "verdicts.json").read_text())
    for reading in READINGS:
        sc = {c: json.loads((out / f"score_{reading}_{c}.json").read_text()) for c in CELLS if (out / f"score_{reading}_{c}.json").exists()}
        if not sc:
            continue
        verdicts[reading] = {}
        md.append(f"## {reading}\n")
        for lang in "AB":
            c = load_calib(out, reading, lang)
            md.append(f"Calibration, pooled {lang}: MI half mix {c['mi']['strength']:.3f}, planted MI z {c['mi']['planted_mean']:.1f} (target {c['mi']['target']:.1f}, logged {c['mi']['logged']:.1f}); "
                      f"same-glyph half q {c['same']['strength']:.3f}, planted same z {c['same']['planted_mean']:.2f} (target {c['same']['target']:.2f}, logged {c['same']['logged']:.2f}).\n")
        for key, label, tkey, pkey, hkey in (("mi", "MI half (plant 1)", "testable_mi", "present_mi", "hits_mi"),
                                             ("same", "Same-glyph half (plant 2)", "testable_same", "present_same", "hits_same"),
                                             ("item2", "Item 2, both halves", "testable_item2", "present_item2", None)):
            rows = {c: dict(testable=v[tkey], present=v[pkey]) for c, v in sc.items() if c in DECIDE}
            verdicts[reading][key] = call(rows)
            md.append(f"### {label}: **{verdicts[reading][key]}** (deciding hands 1, 2, 3)\n")
            md.append("| Hand | Lines | Plant found /20 | Gate | Bar | Value | Present | MI z | Same O/E | Same z |")
            md.append("|---|---:|---:|---|---:|---:|---|---:|---:|---:|")
            for c, v in sc.items():
                val = v["value"]
                if key == "mi":
                    hits, bar, x = v["hits_mi"], v["bar_mi"], val["mi_z"]
                    bars = f"> {bar:.2f}"
                elif key == "same":
                    hits, bar, x = v["hits_same"], v["bar_same"], val["same_z"]
                    bars = f"< {bar:.2f}"
                else:
                    hits, x = f"{v['hits_mi']} / {v['hits_same']}", None
                    bars = f"> {v['bar_mi']:.2f} and < {v['bar_same']:.2f}"
                md.append(f"| {c}{'' if c in DECIDE else ' (descriptive)'} | {v['lines']} | {hits} | {'testable' if v[tkey] else 'untestable'} | {bars} | "
                          f"{'' if x is None else format(x, '.2f')} | {'yes' if v[pkey] else 'no'} | {val['mi_z']:.1f} | {val['same_oe']:.2f} | {val['same_z']:.1f} |")
            md.append("")
        md.append(f"Beside, the item's own pooled-bar call as T690 reported it (MI z >= 4 and same z <= -4): item 2 {t690v[reading]}.\n")
        b = out / f"boot_{reading}.json"
        if b.exists():
            bj = json.loads(b.read_text())
            md.append("Hand 3's same-glyph O/E minus the others', page bootstrap, 2,000 draws (exact null expectation, not the screen's 200 permutations):\n")
            md.append("| Hand | Pages | O | E | O/E |\n|---|---:|---:|---:|---:|")
            for c, o in bj["obs"].items():
                md.append(f"| {c} | {o['pages']} | {o['O']:.0f} | {o['E']:.1f} | {o['oe']:.3f} |")
            md.append("\n| Difference | Observed | 95% interval | Draws above 0 |\n|---|---:|---|---:|")
            for k, d in bj["cmp"].items():
                md.append(f"| {k} | {d['diff']:+.3f} | {d['lo']:+.3f} to {d['hi']:+.3f} | {d['frac_positive']:.1%} |")
            md.append("")
        md.append("Reproduction in score: hand values equal T690's: " + ", ".join(f"{c} {'yes' if v['equals_t690'] else 'NO'}" for c, v in sc.items()) + "\n")
    (out / "t719.md").write_text("\n".join(md) + "\n")
    (out / "verdicts.json").write_text(json.dumps(verdicts))
    print("\n".join(md))


if __name__ == "__main__":
    repo, dl, out = Path(ARGS[1]).resolve(), Path(ARGS[4]).resolve(), Path(ARGS[5]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    P.setup(repo, ARGS[2], dl)
    mode = ARGS[6]
    if mode == "repro":
        repro(repo, out)
    elif mode == "report":
        report(out)
    elif mode == "calib":
        calib(repo, ARGS[7], ARGS[8], ARGS[9], out)
    elif mode == "boot":
        boot(repo, ARGS[7], out)
    else:
        for c in ARGS[8].split(","):
            (gate_cell if mode == "gate" else score_cell)(repo, ARGS[7], c, out)
