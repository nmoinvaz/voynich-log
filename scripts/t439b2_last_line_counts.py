"""T439b2 (exploratory, after T439b): how many words stand on a B paragraph's last line?

T439b put the missing short last lines between the pad and plan plants (rho .90 / .83). Here, chosen after that result
with no decision rule: the share of B paragraphs (3+ lines, as T439b) whose last line holds 1, 2, ... 9, 10+ words, for
the Voynich, the own-word greedy pour (five seeds) and the pad and plan plants on it. Also the mean fill of 4+-word last
lines, and the share per tenth of fill. Writes t439b2.md and t439b2.svg.
Usage: t439b2_last_line_counts.py REPO BIBLES WORK DL OUT_DIR
"""
import collections, random, statistics, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402
import t434l_widows as W  # noqa: E402
import t439b_paragraph_end_mass as P  # noqa: E402
from data_graphs import INK, SERIES, Svg, axes, better_hint, callout, caption, dodge_markers, footnote, host_specs, legend, marker  # noqa: E402

KMAX = 10


def dist(ps):
    c = collections.Counter(min(len(ls[-1]), KMAX) for pg, ls in ps); n = sum(c.values())
    fills = [P.bins(ls)[1] for pg, ls in ps if len(ls[-1]) >= 4]
    return [c[k] / n for k in range(1, KMAX + 1)], n, statistics.mean(fills)


if __name__ == "__main__":
    repo, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); md = ["## T439b2 (exploratory): words on a B paragraph's last line\n"]
    rows, tenths = {}, {}
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); mv = statistics.mean(len(w) for l in L for w in l["words"]); lay = {l["page"]: l["lang"] for l in L}
        ps = [(pg, ls) for pg, ls in W.paras(L) if len(ls) >= 3 and lay[pg] == "B"]
        allp = [(pg, ls) for pg, ls in W.paras(L) if len(ls) >= 3]
        own = [w for l in L if l["clean"] and l["ltype"] == "P0" for w in l["words"]]; random.Random(P.SEED).shuffle(own)
        po = [(pg, ls) for pg, ls in P.pours(allp, own, mv) if lay[pg] == "B"]
        sets = {f"Voynich {v}": ps, f"pad plant ({v})": P.plant(po, own, "pad", random.Random(P.SEED + 3)),
                f"plan plant ({v})": P.plant(po, own, "plan", random.Random(P.SEED + 4)), f"own-word pour ({v})": po}
        md += [f"### {v}\n", "| Text | Paragraphs | " + " | ".join(str(k) for k in range(1, KMAX)) + f" | {KMAX}+ | Mean fill, 4+ words |",
               "|---|---:|" + "---:|" * KMAX + "---:|"]
        for name, s in sets.items():
            d, n, mf = dist(s); rows[name] = d
            md.append(f"| {name} | {n} | " + " | ".join(f"{x:.3f}" for x in d) + f" | {mf:.3f} |")
        md += ["", "Fill of the last line (width over the mean of the paragraph's other lines), share per tenth:", "",
               "| Text | " + " | ".join(f"{k / 10:.1f}" for k in range(10)) + " |", "|---|" + "---:|" * 10]
        for name, s_ in sets.items():
            c = collections.Counter(min(int(P.bins(ls)[1] * 10), 9) for pg, ls in s_); n = sum(c.values()); tenths[name] = [c[k] / n for k in range(10)]
            md.append(f"| {name} | " + " | ".join(f"{c[k] / n:.3f}" for k in range(10)) + " |")
        md.append("")
    (outd / "t439b2.md").write_text("\n".join(md)); print("\n".join(md))

    order = ["Voynich ZL", "Voynich IT2a", "pad plant (ZL)", "plan plant (ZL)", "own-word pour (ZL)"]
    colors = dict(zip(order, SERIES[:4] + [SERIES[-1]]))
    svg = Svg(760); x0, y0, w, h = 70, 92, 600, 300
    caption(svg, 16, 20, "How full is a B paragraph's last line?", "Share of B paragraphs of 3+ lines per tenth of last-line fill (width over the mean "
            "of the paragraph's other lines). Exploratory.")
    svg.text(16, 52, "Pour: T434l's own-word greedy pour, five seeds; plants: T439b's pad (to 4 words) and plan on it.", size=10)
    top = max(max(r) for r in tenths.values()) * 1.1
    xm, ym = axes(svg, x0, y0, w, h, (0, 1), (0, round(top + .005, 2)), "last-line fill (share of a full line, in tenths)",
                  "share of paragraphs", xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: f"{v:.2f}")
    raw = {i: {k: (xm(k / 10 + .05), ym(tenths[name][k])) for k in range(10)} for i, name in enumerate(order)}
    pts = dodge_markers(raw)
    for i, name in enumerate(order):
        c = colors[name]; d = " ".join(f"{'M' if k == 0 else 'L'}{raw[i][k][0]:.1f},{raw[i][k][1]:.1f}" for k in range(10))
        svg.add(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="1.5" opacity="0.6"/>')
        for k in range(10): marker(svg, "circle", pts[i][k][0], pts[i][k][1], c, f"{name}: fill {k / 10:.1f}-{(k + 1) / 10:.1f}, {tenths[name][k]:.3f}")
    callout(svg, xm(.05), ym(tenths["Voynich ZL"][0]), "almost no short last lines", dx=24, dy=-150)
    callout(svg, xm(.55), ym(tenths["Voynich ZL"][5]), "peak near half a line", dx=60, dy=-12)
    callout(svg, xm(.95), ym(tenths["Voynich ZL"][9]), "fewer full last lines", dx=-30, dy=56)
    legend(svg, x0 + w, 80, [(n, colors[n]) for n in order])
    better_hint(svg, x0, y0, w, h, "right", label="more common")
    rev = subprocess.run(["git", "-C", str(Path(__file__).parent), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    hgt = footnote(svg, ["ZL3b-n and IT2a-n (archive 816e49d8)", f"t439b2_last_line_counts.py at {rev}"], host_specs(), [], y0 + h + 50)
    (outd / "t439b2.svg").write_text(svg.finish(hgt))
    print("\n".join(f"{n}: " + " ".join(f"{x:.3f}" for x in tenths[n]) for n in order))
