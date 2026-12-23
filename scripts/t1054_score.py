"""T478: score the lookahead arms with T606's scorers and the L measure. Plan: results/t478/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t478_score.py REPO BIBLES WORK DL OUTDIR SLOTDL STAGE [ARG]
STAGE: voy | rows TAG | L | report"""
import json, math, os, random, statistics, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t478_boot as BOOT  # noqa: E402

BOOT.point(sys.argv[1])
RES = HERE.parent / "results"
REV = HERE.parent / "rev/t583_interior_y_origin.py"

_run = subprocess.run


def _git_show(cmd, *a, **k):
    if isinstance(cmd, list) and "show" in cmd and str(cmd[-1]).endswith("t583_interior_y_origin.py"):
        return subprocess.CompletedProcess(cmd, 0, stdout=REV.read_text(), stderr="")
    return _run(cmd, *a, **k)


subprocess.run = _git_show
import t606_pair_scorecard as S  # noqa: E402
subprocess.run = _run
import t448_abbreviated_latin as T448  # noqa: E402
import numpy as np  # noqa: E402

G, SH, SC = S.G, S.SH, S.SC
OUT = RES / "t1054/replay"
SEEDS = list(range(980, 985))
TAGS = ["p000", "p025", "p050", "p100"]
ARMS = {"p000": "the pair (p 0)", "p025": "p .25", "p050": "p .5", "p100": "p 1"}
med = statistics.median


def folder(tag): return RES / "t595" if tag == "p000" else OUT / tag


def book(tag, seed):
    T = {L: G.load(folder(tag) / f"{L}_seed{seed}") for L in "AB"}
    lines, out = {}, {}
    for L in "AB":
        lines[L], paras = G.view(T[L], L)
        out[L] = {**G.echo(lines[L]), **G.openings(paras, L), **S.own_traits(T[L], lines[L])}
    for k, v in S.pooled(T, lines).items(): out.setdefault(k, {}).update(v)
    return out


def rows_of(V, runs, bad=()):
    rows = []
    for key, name, src, secs, f in S.TRAITS:
        for L in ("A", "B", "AB")[:3 if "+" in secs else 2]:
            x = ({"status": "control-failed", "values": [runs[s][L][key] for s in SEEDS]} if (L, key) in bad
                 else S.judge(L, key, V, runs))
            rows.append({"section": L, "trait": key, "name": name, "voynich": V[L][key], "descriptive": (L, key) in S.DESCRIPTIVE, **x})
    return rows


def scored(rows): return [r for r in rows if not r["descriptive"] and r["status"] in ("met", "missed")]


def enc(xs):
    d = {}
    return np.array([d.setdefault(x, len(d)) for x in xs], dtype=np.int64)


def link(lines, shuffles=200, seed=478):
    """L: bits between the last glyph of word i and the rest of word i+1 given its first glyph, in-line pairs, and its z."""
    pairs = [(a, b) for ln in lines for a, b in zip(ln, ln[1:])]
    l, f, r = enc([a[-1] for a, b in pairs]), enc([b[0] for a, b in pairs]), enc([b[1:] for a, b in pairs])
    n, nl, nr = len(pairs), l.max() + 1, r.max() + 1
    order = np.argsort(f, kind="stable"); f, l, r = f[order], l[order], r[order]
    cnt = lambda k: np.unique(k, return_inverse=True, return_counts=True)[1:]

    def info(rr):
        flr_i, flr_c = cnt((f * nl + l) * nr + rr); fl_i, fl_c = cnt(f * nl + l); fr_i, fr_c = cnt(f * nr + rr)
        nf = np.bincount(f)[f]
        return float(np.mean(np.log2(flr_c[flr_i] * nf / (fl_c[fl_i] * fr_c[fr_i]))))

    obs, rng = info(r), np.random.default_rng(seed)
    null = []
    for _ in range(shuffles):
        o = np.lexsort((rng.random(n), f))
        null.append(info(r[o]))
    sd = float(np.std(null, ddof=1))
    return {"L": obs, "null": float(np.mean(null)), "sd": sd, "z": (obs - float(np.mean(null))) / sd if sd else float("nan"), "pairs": n}


def flat(T): return [ln for pg in T for para in pg for ln in para]


def latin(L, planted):
    """Bible words in the section's lines as T448's Bible plain; planted: ends set by the next word's second letter."""
    V = SC.structure(L); sk = SC.skeleton(V); vm = SC.mean_len(SC.words(V))
    ws = [w for w in map(T448.norm, S.G.M.vx.bible("Latin")) if w]
    s = [tuple(w) for w in ws]
    off = 30000 if L == "B" and len(s) > 200000 else 0
    T = SC.wrap_into(s[off:], sk, SC.mean_len(s[:20000]) / vm)
    lines = [list(map(tuple, ln)) for ln in flat(T)]
    if planted:
        rnd = random.Random(478)
        for ln in lines:
            for i in range(len(ln) - 2, -1, -1):
                if len(ln[i + 1]) >= 2 and rnd.random() < .5:
                    k = "abcdefghijklmnopqrstuvwxyz".find(ln[i + 1][1])
                    if k >= 0: ln[i] = ln[i][:-1] + ("emstr"[k % 5],)
    return lines


def stage_voy():
    SH.setup()
    V = S.voynich()
    bad, rep, lines = [], S.reported(), ["| Section | Trait | Reported | Here | Equal |", "|---|---|---:|---:|---|"]
    for key, name, src, secs, _ in S.TRAITS:
        for L in ("A", "B", "AB")[:3 if "+" in secs else 2]:
            want, d = rep[L, key]; got = V[L][key]; ok = round(got, d) == round(want, d)
            if not ok: bad.append([L, key])
            lines.append(f"| {L} | {name} | {round(want, d)} | {got:.{d}f} | {'yes' if ok else 'NO'} |")
    old = json.loads((RES / "t606/t606.json").read_text())["voynich"]
    same = all(abs(V[L][k] - old[L][k]) < 1e-12 or (math.isnan(V[L][k]) and math.isnan(old[L][k])) for L in V for k in V[L])
    (OUT / "voynich_t606.json").write_text(json.dumps({"voynich": V, "bad": bad, "same as t606.json": same}, indent=1) + "\n")
    (OUT / "control_t606_voynich.md").write_text("\n".join(lines) + f"\n\n{len(bad)} differ. Equal to results/t606/t606.json: {same}.\n")
    print(f"voynich values: {len(bad)} differ from reported; equal to t606.json: {same}", flush=True)


def stage_rows(tag):
    SH.setup()
    out = {}
    for s in SEEDS:
        out[s] = book(tag, s); print(tag, "seed", s, "done", flush=True)
        (OUT / f"books_{tag}.json").write_text(json.dumps(out, indent=1) + "\n")


def load_books(tag):
    return {int(s): v for s, v in json.loads((OUT / f"books_{tag}.json").read_text()).items()}


def stage_L():
    SH.setup()
    res = {"voynich": {}, "latin": {}, "arms": {}}
    for L in "AB":
        V = SC.structure(L)
        res["voynich"][L] = link(flat(V))
        res["latin"][L] = {"as is": link(latin(L, False)), "planted": link(latin(L, True))}
        print(L, "voynich", res["voynich"][L], "latin", res["latin"][L], flush=True)
    for tag in TAGS:
        for L in "AB":
            for s in SEEDS:
                T = G.load(folder(tag) / f"{L}_seed{s}")
                res["arms"][f"{tag}|{L}|{s}"] = link(flat(T))
            print(tag, L, [round(res["arms"][f"{tag}|{L}|{s}"]["z"], 1) for s in SEEDS], flush=True)
    (OUT / "L.json").write_text(json.dumps(res, indent=1) + "\n")


def misses(L, tag, s):
    runs = (RES / "t595" / f"runs_{L}.json") if tag == "p000" else (OUT / f"runs_{L}_p{tag[1:]}_write.json")
    r = json.loads(runs.read_text())
    voy = json.loads((RES / f"t595/runs_{L}.json").read_text())["voynich"]["t448"]
    return T448.misses(r[f"{L}_seed{s}"]["t448"], voy)


def stage_report(args):
    V = json.loads((OUT / "voynich_t606.json").read_text())
    bad = [tuple(x) for x in V["bad"]]; V = V["voynich"]
    md = ["# T478: the lookahead scribe", "", "Plan: plan.md. Texts: `p025`, `p050`, `p100` here; `p000` is T595's own (control 1).", ""]
    ctl = []

    # control 1 and 2
    c1, c2 = True, True
    md += ["## Controls", "", "### 1. p 0 against T595, byte for byte", "", "| Section | Seed | Lines | Layout |", "|---|---:|---|---|"]
    for L in "AB":
        runs = json.loads((OUT / f"runs_{L}_p000_controls.json").read_text())
        for s in SEEDS:
            same = runs[f"{L}_seed{s}"]["identical to T595"]; c1 &= all(same)
            md.append(f"| {L} | {s} | {'identical' if same[0] else 'DIFFER'} | {'identical' if same[1] else 'DIFFERS'} |")
    md += ["", f"All ten identical: {c1}", "", "### 2. Reader and table checks, every text", "",
           "| Arm | Section | Lowest reader recovery | Shared spellings | Edges changed | Over limit | Sound |", "|---|---|---:|---:|---:|---:|---|"]
    runs = {}
    for tag in TAGS:
        for L in "AB":
            r = json.loads((OUT / (f"runs_{L}_p000_controls.json" if tag == "p000" else f"runs_{L}_p{tag[1:]}_write.json")).read_text())
            runs[tag, L] = r
            ok = len(r) == 5 and all(x.get("sound") for x in r.values()); c2 &= ok
            md.append(f"| {ARMS[tag]} | {L} | {min(x.get('recovered', 0) for x in r.values()):.2%} | {sum(x.get('shared', 0) for x in r.values())} | "
                      f"{sum(x.get('edges_changed', 0) for x in r.values())} | {sum(x.get('over_cap', 0) for x in r.values())} | {ok} |")
    md += ["", f"Every text reads at >= 98.5% and is sound: {c2}", ""]

    # control 4
    books = {t: load_books(t) for t in TAGS}
    rows = {t: rows_of(V, books[t], bad) for t in TAGS}
    old = json.loads((RES / "t606/t606.json").read_text())["rows"]
    mism = [(a["section"], a["trait"]) for a, b in zip(rows["p000"], old)
            if a["status"] != b["status"] or ("median" in b and abs(a["median"] - b["median"]) > 1e-9)]
    c4 = not mism and not bad
    md += ["### 4. T606's scorers on T595's texts reproduce T606", "",
           f"Voynich values differing from T606's reported values: {len(bad)}. Rows whose status or median differs from `results/t606/t606.json`: {len(mism)}"
           + (f" ({mism})" if mism else "") + f". Pass: {c4}", ""]

    # control 3
    Lr = json.loads((OUT / "L.json").read_text())
    c3 = all(Lr["latin"][L]["as is"]["z"] < 2 and Lr["latin"][L]["planted"]["z"] >= 5 for L in "AB")
    md += ["### 3. L calibration in Latin", "", "| Section | Latin as is z | Latin planted z | Voynich z |", "|---|---:|---:|---:|"]
    md += [f"| {L} | {Lr['latin'][L]['as is']['z']:.1f} | {Lr['latin'][L]['planted']['z']:.1f} | {Lr['voynich'][L]['z']:.1f} |" for L in "AB"]
    md += ["", f"Latin as is under z 2 and planted at z 5 or more, both sections: {c3}. " + ("" if c3 else "L is uncalibrated."), ""]
    ctl = {"identical": c1, "reader": c2, "t606": c4, "L calibrated": c3}
    if not (c1 and c2 and c4):
        md += ["## Verdict: control-failed", ""]
        (OUT / "t478.md").write_text("\n".join(md) + "\n"); print("\n".join(md)); return

    # fitted traits
    keys = T448.KEYS
    n = {(t, L, k): sum(k not in misses(L, t, s) for s in SEEDS) for t in TAGS for L in "AB" for k in keys}
    state = {}
    for t in TAGS[1:]:
        st = {}
        for L in "AB":
            for k in keys:
                n0, n1 = n["p000", L, k], n[t, L, k]
                st[L, k] = "keeps" if n1 >= min(n0, 4) else "loses" if n1 <= n0 - 2 else "slips"
        state[t] = st
    R0 = len(scored(rows["p000"]))
    R0met = sum(r["status"] == "met" for r in scored(rows["p000"]))
    verdict_rows = []
    for t in TAGS:
        sc = scored(rows[t]); verdict_rows.append((t, sum(r["status"] == "met" for r in sc), len(sc)))
    met = {t: m for t, m, _ in verdict_rows}
    arm_ok, arm_lost = {}, {}
    for t in TAGS[1:]:
        c = collections_counter(state[t].values())
        arm_ok[t] = c["keeps"] == 24 and met[t] >= met["p000"] + 3
        arm_lost[t] = c["loses"] > 0 or met[t] <= met["p000"]
    verdict = "favored" if any(arm_ok.values()) else "refuted" if all(arm_lost.values()) else "undecided"

    md += ["## Results", "", f"Unfitted rows scored: {verdict_rows[0][2]}. Pair (p 0) meets {met['p000']}.", "",
           "### Unfitted rows met, fitted traits kept, L", "",
           "| Arm | Unfitted rows met | Gain over the pair | Fitted cells kept / slip / lost (of 24) | Strict: cells met on >= 4 of 5 seeds (of 24) | Verdict arm |",
           "|---|---:|---:|---|---:|---|"]
    for t in TAGS:
        if t == "p000":
            strict = sum(n[t, L, k] >= 4 for L in "AB" for k in keys)
            md.append(f"| {ARMS[t]} | {met[t]} | 0 | baseline | {strict} | baseline |"); continue
        c = collections_counter(state[t].values()); strict = sum(n[t, L, k] >= 4 for L in "AB" for k in keys)
        md.append(f"| {ARMS[t]} | {met[t]} | {met[t] - met['p000']:+d} | {c['keeps']} / {c['slips']} / {c['loses']} | {strict} | "
                  f"{'keeps all and gains 3' if arm_ok[t] else 'loses a cell or no gain' if arm_lost[t] else 'neither'} |")
    md += ["", f"## Verdict: {verdict}", ""]

    md += ["### Arm x section x seed", "", "| Arm | Section | Seed | Fitted traits met (of 12) | Missed | L (bits) | L z |", "|---|---|---:|---:|---|---:|---:|"]
    for t in TAGS:
        for L in "AB":
            for s in SEEDS:
                m = misses(L, t, s); z = Lr["arms"][f"{t}|{L}|{s}"]
                md.append(f"| {ARMS[t]} | {L} | {s} | {12 - len(m)} | {', '.join(m) or '-'} | {z['L']:.4f} | {z['z']:.1f} |")
    md += ["", "### Unfitted rows met, by section", "", "| Arm | A | B | A+B |", "|---|---:|---:|---:|"]
    for t in TAGS:
        sc = scored(rows[t])
        md.append(f"| {ARMS[t]} | " + " | ".join(f"{sum(r['section'] == L and r['status'] == 'met' for r in sc)} of {sum(r['section'] == L for r in sc)}" for L in ("A", "B", "AB")) + " |")
    md += ["", "### Unfitted rows by arm (median over seeds; * = met)", "", "| Section | Trait | Voynich | " + " | ".join(ARMS[t] for t in TAGS) + " |",
           "|---|---|---:|" + "---:|" * len(TAGS)]
    for i, r in enumerate(rows["p000"]):
        if r["status"] == "untestable" and "median" not in r: continue
        f = next(x[4] for x in S.TRAITS if x[0] == r["trait"])
        cells = []
        for t in TAGS:
            x = rows[t][i]
            cells.append("-" if "median" not in x else f.format(x["median"]) + ("*" if x["status"] == "met" else ""))
        md.append(f"| {r['section']} | {r['name']}{' (descriptive)' if r['descriptive'] else ''} | {f.format(r['voynich'])} | " + " | ".join(cells) + " |")
    md += ["", "### Fitted trait cells: seeds met (of 5), pair then each arm", "", "| Section | Trait | " + " | ".join(ARMS[t] for t in TAGS) + " | State at p .25 / .5 / 1 |",
           "|---|---|" + "---:|" * len(TAGS) + "---|"]
    for L in "AB":
        for k in keys:
            md.append(f"| {L} | {k} | " + " | ".join(str(n[t, L, k]) for t in TAGS) + " | " + " / ".join(state[t][L, k] for t in TAGS[1:]) + " |")

    # L table
    md += ["", "### L by arm (median over seeds)", "", "| Text | A: L bits | A: z | B: L bits | B: z |", "|---|---:|---:|---:|---:|"]
    md.append("| Voynich | " + " | ".join(f"{Lr['voynich'][L][k]:.4f}" if k == "L" else f"{Lr['voynich'][L][k]:.1f}" for L in "AB" for k in ("L", "z")) + " |")
    for t in TAGS:
        md.append(f"| {ARMS[t]} | " + " | ".join(
            (f"{med(Lr['arms'][f'{t}|{L}|{s}']['L'] for s in SEEDS):.4f}" if k == "L" else f"{med(Lr['arms'][f'{t}|{L}|{s}']['z'] for s in SEEDS):.1f}")
            for L in "AB" for k in ("L", "z")) + " |")

    # habit shares
    md += ["", "### How much the tables let the habit change (share of tokens, mean over the five seeds)", "",
           "| Text | Section | Tokens | More than one spelling | More than one ending glyph | Ending pair counts differ | Habit would change the spelling |", "|---|---|---:|---:|---:|---:|---:|"]
    for t in ("p000", "p100"):
        for L in "AB":
            h = [x["habit"] for x in runs[t, L].values()]
            mean = lambda k: statistics.mean(x[k] for x in h)
            md.append(f"| {ARMS[t]} | {L} | {mean('tokens'):.0f} | {mean('more than one spelling'):.1%} | {mean('more than one ending glyph'):.1%} | "
                      f"{mean('endings differ in pair count'):.1%} | {mean('habit would change the spelling'):.1%} |")
    md += ["", "![Unfitted rows met per arm](t478.svg)", ""]
    (OUT / "t478.md").write_text("\n".join(md) + "\n")
    (OUT / "t478.json").write_text(json.dumps({"verdict": verdict, "controls": ctl, "met": met,
                                               "state": {t: {f"{L}|{k}": v for (L, k), v in st.items()} for t, st in state.items()},
                                               "seeds met": {f"{t}|{L}|{k}": v for (t, L, k), v in n.items()}}, indent=1) + "\n")
    graph(verdict_rows)
    print("\n".join(md))


def collections_counter(it):
    import collections
    return collections.Counter(it)


def graph(vr):
    import data_graphs as dg
    svg = dg.Svg(760)
    top = dg.caption(svg, 16, 24, "Unfitted trait rows met by the lookahead scribe",
                     "T606's 27 rows on T595 seeds 980-984, median over seeds. Gray bar: T595's pair (p 0).") + 4
    x, w, h = 150, 520, 40 * len(vr)
    xm, ym = dg.axes(svg, x, top, w, h, (0, 27), (0, len(vr)), "unfitted rows met (of 27)", "scribe", yfmt=lambda v: "")
    for i, (t, m, n) in enumerate(vr):
        y0 = ym(i + .5)
        svg.text(x - 8, y0 + 4, ARMS[t], 12, dg.INK, anchor="end")
        fill = dg.SERIES[-1] if t == "p000" else dg.SERIES[2]
        svg.add(f'<path d="{dg.bar_path(x, y0 - 12, max(xm(m) - x, 1), 24)}" fill="{fill}"><title>{ARMS[t]}: {m} of {n} rows met</title></path>')
        svg.text(xm(m) + 8, y0 + 4, str(m), 12, dg.INK, tabular=True)
    svg.line(xm(vr[0][1]), top, xm(vr[0][1]), top + h, dg.INK, 1.5)
    dg.callout(svg, xm(vr[0][1]), ym(len(vr) - .5), "the pair", dx=30, dy=-12)
    dg.better_hint(svg, x, top, w, h, "axis", label="more rows met")
    height = dg.footnote(svg, ["scripts/t478_look.py, t478_score.py", "T606 scorers, unchanged"], dg.host_specs(), [],
                         top + h + 44, "github.com/nmoinvaz/voynich-log")
    (OUT / "t478.svg").write_text(svg.finish(height))


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    stage = sys.argv[7]
    OUT.mkdir(parents=True, exist_ok=True)
    {"voy": stage_voy, "rows": lambda: stage_rows(sys.argv[8]), "L": stage_L, "report": lambda: stage_report(sys.argv[8:])}[stage]()
