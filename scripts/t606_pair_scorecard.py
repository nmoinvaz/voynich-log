"""T606: the two-scribe pair (T595) on traits it was never fitted to. Plan: results/t606/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t606_pair_scorecard.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import json, math, multiprocessing, os, random, statistics, subprocess, sys, types
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t549_glance_habits as G  # noqa: E402
import t554_sheet_revisions as SH  # noqa: E402
import t379_lead_in as LI  # noqa: E402
import t582_vocab as VO  # noqa: E402
import t492_swaps as SW  # noqa: E402
import t592_split_size as SP  # noqa: E402
import data_graphs as dg  # noqa: E402

RES = HERE.parent / "results"
SEEDS = range(980, 985)
SIZES = ("1000", "4000", "8000")
T583_REV = "c19e0b4"
med = statistics.median


def from_branch(name):
    src = subprocess.run(["git", "-C", str(HERE.parent), "show", f"{T583_REV}:scripts/{name}.py"],
                         check=True, capture_output=True, text=True).stdout
    mod = types.ModuleType(name); mod.__file__ = str(HERE / f"{name}.py")
    exec(compile(src, mod.__file__, "exec"), mod.__dict__)
    return mod


Y = from_branch("t583_interior_y_origin")
SC = SH.SC


def split_shares(T):
    runs = SP.curves(SP.pagewords(T))
    return {n: SP.summary([runs], int(n), "random")["split"] for n in SIZES}


def shlead(lines):
    T, mid = LI.collect(lines, "start")
    return LI.test(T, mid, "sh", random.Random(379), LI.NPERM) or {
        "d": None, "n": sum(x == "sh" and lab == "edge" for x, _, lab in T)}


def own_traits(T, view_lines):
    """Traits that read one section's text alone."""
    y = Y.lead([["".join(w) for w in ln] for pg in T for para in pg for ln in para])
    sh = shlead(view_lines)
    drop = VO.score(VO.pairs(T)); jump = SW.score(T)
    x = {f"split{n}": v for n, v in split_shares(T).items()}
    x.update(yshare=y["y_share_open"], yall=y["all_open"], yn=y["y_words"], sh=sh["d"], shn=sh["n"],
             drop=drop["drop"], drop_p=drop["p"], jump=jump["diff"], jump_p=jump["p"])
    return x


def pooled(T, lines):
    b = SH.sheet_stats(T)
    out = {"AB": {"partner": b["partner"], "slope": b["slope"], "sh": shlead(lines["A"] + lines["B"])["d"]}}
    for L in "AB": out[L] = {"partner": b[f"partner_{L}"], "slope": b[f"slope_{L}"]}
    return out


def book(seed):
    T = {L: G.load(RES / f"t595/{L}_seed{seed}") for L in "AB"}
    lines, out = {}, {}
    for L in "AB":
        lines[L], paras = G.view(T[L], L)
        out[L] = {**G.echo(lines[L]), **G.openings(paras, L), **own_traits(T[L], lines[L])}
    for k, v in pooled(T, lines).items(): out.setdefault(k, {}).update(v)
    print("seed", seed, "done", flush=True)
    return seed, out


def voynich():
    """Each value through the code path of its task."""
    zl = G.voy_lines(G.M.vx.REPO / "voynich_20261028/data/ZL3b-n.txt")
    hdr, rows = G.headers(G.M.vx.REPO), G.zl_lines(G.M.vx.REPO)
    r = random.Random(358); G.echo(zl, r)  # T549 ran one stream over A+B, A, B
    out, lines = {}, {}
    for L in "AB":
        lines[L] = [l for l in zl if l[0] == L]
        out[L] = {**G.echo(lines[L], r), **G.openings(G.Q.T.build(rows, L, hdr), L),
                  **own_traits(SC.structure(L), lines[L])}
        # T592 measured U.V, not scorecard.structure
        out[L].update({f"split{n}": v for n, v in split_shares(SH.U.V[L]).items()})
    for k, v in pooled({L: SH.U.V[L] for L in "AB"}, lines).items(): out.setdefault(k, {}).update(v)
    return out


def reported():
    """(section, trait) -> (value, decimals) as the source task gave it."""
    t554 = json.loads((RES / "t554/t554.json").read_text())["voynich sheet"]
    out = {("AB", "partner"): (-12.12, 2), ("AB", "slope"): (1.689, 3), ("AB", "sh"): (.22, 2)}
    for L, a in (("A", (.031, .48, 15.3, .94, .082, .237, .313, .328, .15, -.0386, -.0068)),
                 ("B", (.059, .77, 11.6, .89, .081, .193, .259, .365, .21, .0061, .0132))):
        for key, v, d in zip(("peak", "open", "mi_z", "word", "split1000", "split4000", "split8000", "yshare", "sh", "drop", "jump"),
                             a, (3, 2, 1, 2, 3, 3, 3, 3, 2, 4, 4)):
            out[L, key] = v, d
        for key in ("partner", "slope"): out[L, key] = t554[f"{key}_{L}"], 6
    return out


# key, name, source, sections, format
TRAITS = [
    ("peak", "echo peak", "T549", "AB", "{:+.3f}"),
    ("open", "same-opening O/E", "T549", "AB", "{:.2f}"),
    ("mi_z", "opening MI z", "T549", "AB", "{:.1f}"),
    ("word", "same word twice O/E", "T549", "AB", "{:.2f}"),
    ("partner", "partner excess", "T554", "AB+", "{:+.2f}"),
    ("slope", "nesting slope", "T554", "AB+", "{:+.2f}"),
    ("split1000", "split share at 1,000 words", "T592", "AB", "{:.1%}"),
    ("split4000", "split share at 4,000 words", "T592", "AB", "{:.1%}"),
    ("split8000", "split share at 8,000 words", "T592", "AB", "{:.1%}"),
    ("yshare", "y-initial words opening a line", "T583", "AB", "{:.1%}"),
    ("sh", "sh lead-in difference", "F392", "AB+", "{:+.2f}"),
    ("drop", "paragraph vocabulary drop", "T582", "AB", "{:+.4f}"),
    ("jump", "paragraph glyph-mix jump", "T575", "AB", "{:+.4f}"),
]
NULL = {"peak": 0, "open": 1, "mi_z": 0, "word": 1, "partner": 0, "slope": 0, "sh": 0, "drop": 0, "jump": 0}
DESCRIPTIVE = {("A", "drop"), ("A", "jump")}


def band(L, key, v):
    """(low, high, width, is 25% fallback)"""
    if key == "peak": return .028, .088, .060, False
    if key == "open": return v - .10, v + .10, .20, False
    if key == "word": return v - .15, v + .15, .30, False
    if key == "partner" and L == "AB": return -16.59, -7.72, 8.87, False
    if key == "slope" and L == "AB": return -math.inf, 6.47, 6.47 - v, False
    if key == "drop" and L == "B": return -.0086, .0179, .0265, False
    if key == "jump" and L == "B": return .0043, .0175, .0132, False
    return v - .25 * abs(v), v + .25 * abs(v), .5 * abs(v), True


def judge(L, key, V, runs):
    v = V[L][key]; xs = [runs[s][L][key] for s in SEEDS]
    have = [x for x in xs if x is not None and not math.isnan(x)]
    if len(have) < 3: return {"values": xs, "status": "untestable"}
    m = med(have); lo, hi, width, fallback = band(L, key, v)
    inside = lo <= m <= hi
    wrong_side = False
    if fallback and (key in NULL or key == "yshare"):
        if key == "yshare":
            base = med(runs[s][L]["yall"] for s in SEEDS); wrong_side = (m > base) != (v > V[L]["yall"])
        else:
            wrong_side = (m > NULL[key]) != (v > NULL[key])
    dist = max(lo - m, m - hi, 0) / width
    return {"values": xs, "median": m, "low": min(have), "high": max(have), "band": [lo, hi], "fallback": fallback,
            "wrong_side": wrong_side, "distance": dist, "status": "met" if inside and not wrong_side else "missed"}


def band_text(x, f):
    lo, hi = x["band"]
    s = f"below {f.format(hi)}" if lo == -math.inf else f"{f.format(lo)} to {f.format(hi)}"
    return s + (" (25%)" if x["fallback"] else "")


def graph(rows, out):
    panels = [(L, [r for r in rows if r["section"] == L and "median" in r]) for L in ("A", "B", "AB")]
    lo, hi, left, right, step = -2.0, 3.0, 250, 920, 24
    svg = dg.Svg(1000)
    dg.caption(svg, 16, 24, "Two-scribe pair against the Voynich, traits it was not fitted to",
               "Model / Voynich per trait: dot is the median of five seeds, line the seed range, shaded box the band. "
               "1 = equal to the Voynich.")
    dg.legend(svg, 984, 56, [("met", dg.SERIES[2]), ("missed", dg.SERIES[7]), ("descriptive only", dg.SERIES[-1])])
    ax = dg.Axis(lo, hi, left, right); clip = lambda v: min(max(v, lo), hi)
    y = 80
    for L, rs in panels:
        svg.text(16, y, {"A": "Section A", "B": "Section B", "AB": "A+B pooled"}[L], 12, dg.INK, weight="bold")
        top, bottom = y + 8, y + 8 + step * len(rs)
        for t in ax.ticks():
            svg.line(ax(t), top, ax(t), bottom, dg.GRID); svg.text(ax(t), bottom + 14, f"{t:g}", 11, anchor="middle", tabular=True)
        svg.line(ax(1), top, ax(1), bottom, dg.INK_SOFT)
        for i, r in enumerate(rs):
            cy, v = top + step * (i + .5), r["voynich"]
            color = dg.SERIES[-1] if r["descriptive"] else dg.SERIES[2 if r["status"] == "met" else 7]
            svg.text(left - 10, cy + 4, r["name"], 11, dg.INK, anchor="end")
            b = sorted(x / v for x in r["band"])
            x0, x1 = ax(clip(b[0])), ax(clip(b[1]))
            svg.add(f'<rect x="{x0:.1f}" y="{cy - 8:.1f}" width="{max(x1 - x0, 1):.1f}" height="16" '
                    f'fill="{dg.INK_SOFT}" fill-opacity="0.18"/>')
            seeds = sorted((r["low"] / v, r["high"] / v)); m = r["median"] / v
            svg.line(ax(clip(seeds[0])), cy, ax(clip(seeds[1])), cy, color, 2)
            f = r["format"]
            dg.marker(svg, "circle", ax(clip(m)), cy, color,
                      f"{r['name']} {L}: model {f.format(r['median'])}, Voynich {f.format(v)}, ratio {m:.2f}")
            if (L, r["trait"]) == ("A", "open"): dg.callout(svg, ax(clip(m)), cy, "farthest miss", dx=40, dy=30)
            if (L, r["trait"]) == ("B", "yshare"): dg.callout(svg, ax(clip(m)), cy, "below the model's own line-opening share", dx=110, dy=4)
            if not lo <= m <= hi: svg.text(right + 10, cy + 4, f"off scale: {m:.1f}", 10, tabular=True)
        svg.text((left + right) / 2, bottom + 30, "model value / Voynich value (ratio)", 11, anchor="middle")
        y = bottom + 56
    height = dg.footnote(svg, ["scripts/t606_pair_scorecard.py on T595 seeds 980-984", "ZL3b"], dg.host_specs(), [],
                         y, "github.com/nmoinvaz/voynich-log")
    (out / "t606.svg").write_text(svg.finish(height))


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out = Path(sys.argv[5]).resolve(); out.mkdir(parents=True, exist_ok=True)
    SH.setup()
    V = voynich()
    bad = []
    ctl = ["## T606 control: Voynich values against each task's reported value", "",
           "| Section | Trait | Source | Reported | Here | Equal |", "|---|---|---|---:|---:|---|"]
    rep = reported()
    for key, name, src, secs, _ in TRAITS:
        for L in ("A", "B", "AB")[:3 if "+" in secs else 2]:
            want, d = rep[L, key]; got = V[L][key]; ok = round(got, d) == round(want, d)
            if not ok: bad.append((L, key))
            ctl.append(f"| {L} | {name} | {'T556' if (L, key) == ('A', 'jump') else src} | {round(want, d)} | {got:.{d}f} | {'yes' if ok else 'NO'} |")
    ctl += ["", f"{len(bad)} of {len(rep)} differ. Rows that differ are left out of the verdicts."]
    (out / "controls.md").write_text("\n".join(ctl) + "\n"); print("\n".join(ctl), flush=True)

    with multiprocessing.get_context("fork").Pool(2) as pool:
        runs = dict(pool.imap_unordered(book, SEEDS, 1))

    rows = []
    for key, name, src, secs, f in TRAITS:
        for L in ("A", "B", "AB")[:3 if "+" in secs else 2]:
            x = {"status": "control-failed", "values": [runs[s][L][key] for s in SEEDS]} if (L, key) in bad else judge(L, key, V, runs)
            rows.append({"section": L, "trait": key, "name": name, "source": src, "format": f, "voynich": V[L][key],
                         "descriptive": (L, key) in DESCRIPTIVE, **x})
    scored = [r for r in rows if not r["descriptive"] and r["status"] in ("met", "missed")]
    misses = sorted((r for r in scored if r["status"] == "missed"), key=lambda r: (-r["distance"], r["section"], r["name"]))
    md = ["# T606: the two-scribe pair on traits it was never fitted to", "",
          "T595 A and B, seeds 980-984. Plan: plan.md. Controls: controls.md.", "",
          f"Met {len(scored) - len(misses)} of {len(scored)} scored trait-section rows, missed {len(misses)}. "
          "Rows marked * are descriptive in their source task and are not counted.", "",
          "Distance is how far the median lies outside the band, in band widths."]
    for L, title in (("A", "Section A"), ("B", "Section B"), ("AB", "A+B pooled")):
        md += ["", f"## {title}", "", "| Trait | Source | Voynich | Model median | Seed range | Band | Result | Distance |",
               "|---|---|---:|---:|---:|---:|---|---:|"]
        for r in rows:
            if r["section"] != L: continue
            f = r["format"]; n = r["name"] + (" *" if r["descriptive"] else "")
            if "median" not in r:
                md.append(f"| {n} | {r['source']} | {f.format(r['voynich'])} | - | - | - | {r['status']} | - |"); continue
            md.append(f"| {n} | {r['source']} | {f.format(r['voynich'])} | {f.format(r['median'])} | {f.format(r['low'])} to {f.format(r['high'])} "
                      f"| {band_text(r, f)} | {r['status']}{' (wrong side of null)' if r['wrong_side'] else ''} | {r['distance']:.2f} |")
    md += ["", "## Misses, farthest first", "", "| Rank | Section | Trait | Voynich | Model median | Distance |", "|---:|---|---|---:|---:|---:|"]
    md += [f"| {i} | {r['section']} | {r['name']} | {r['format'].format(r['voynich'])} | {r['format'].format(r['median'])} | {r['distance']:.2f} |"
           for i, r in enumerate(misses, 1)]
    md += ["", "## Line openings in detail", "", "| Section | Text | y-initial words | Open a line | All words opening a line | sh line-initial words |",
           "|---|---|---:|---:|---:|---:|"]
    for L in "AB":
        for name, xs in (("Voynich", [V[L]]), ("model median", [runs[s][L] for s in SEEDS])):
            md.append(f"| {L} | {name} | {med(x['yn'] for x in xs):.0f} | {med(x['yshare'] for x in xs):.1%} | "
                      f"{med(x['yall'] for x in xs):.1%} | {med(x['shn'] for x in xs):.0f} |")
    md += [
        '',
        '![Model over Voynich per trait and section](t606.svg)',
        '',
        '## Notes (written after the numbers; exploratory)',
        '',
        "- Both met rows are bands that hold the null. The pooled slope band is one-sided (the model's +0.07 is flat), and B's vocabulary-drop band is running Latin's range. Neither shows a habit the scribes have.",
        '- The paragraph traits depend on the plaintext as much as on the scribe. The pair enciphers running Genesis, with no new topic at paragraph starts, so the B glyph-mix miss does not by itself call for a scribe habit (F653).',
        '- Every row at chance in the model (echo, openings, partner leaves, sh, y) needs a habit of looking back at the page or of treating the line start differently. Neither scribe has one.',
        '- y-initial words open a model line less often than words in general (A 7.3% against 14.7%, B 5.3% against 11.3%), the opposite of the manuscript.',
        '- Near misses on single seeds: A echo peak and A nesting slope reach the band on at least one seed; B split share at 8,000 words reaches 19.5% against a 19.4% floor.',
    ]
    (out / "t606.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
    for r in rows:
        if "band" in r: r["band"] = [None if x == -math.inf else x for x in r["band"]]
    (out / "t606.json").write_text(json.dumps({"seeds": list(SEEDS), "control_failed": bad, "voynich": V, "runs": runs, "rows": rows}, indent=1) + "\n")
    for r in rows:
        if "band" in r: r["band"] = [-math.inf if x is None else x for x in r["band"]]
    graph(rows, out)
