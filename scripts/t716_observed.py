"""Observed D by room, after the committed gate. Writes observed.json, tables.md and t716.svg.

argv: REPO BIBLES SCRIPTS DL
"""
from pathlib import Path
import json
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as G
import t716_gate as gate
import t716_room as R

OUT = gate.OUT


def measure(text):
    rows = text["rows"]
    pages = [r["page"] for r in rows]
    d = np.array([r["d"] for r in rows])
    plant = gate.Plant(text)
    idle, _ = plant.draws(0, gate.uniforms(1716, 200, len(rows)))
    idle_room = plant.draws(0, gate.uniforms(1716, 200, len(rows)))[1]
    before_room = R.room(rows, True)
    out = dict(key=text["key"], final=text["final"], left=text["left"], lines=len(rows), pages=len(set(pages)),
               d=float(d.mean()), all_final_d=float(text["all_final_d"]))
    for name, values, nulls in (
            ("room", R.room(rows), [R.contrast(a, b) for a, b in zip(idle, idle_room)]),
            ("before", before_room, [R.contrast(a, before_room) for a in idle])):
        bottom, top = R.terciles(values)
        low, high, empty = R.interval(pages, d, values)
        t = float(R.contrast(d, values))
        out[name] = dict(
            t=t, low=float(low), high=float(high), empty=empty, rho=R.spearman(values, d),
            n=[int(bottom.sum()), int((~bottom & ~top).sum()), int(top.sum())],
            d_by=[float(d[bottom].mean()), float(d[~bottom & ~top].mean()), float(d[top].mean())],
            cuts=[float(x) for x in np.quantile(values, [1 / 3, 2 / 3])],
            null=float(np.mean(nulls)), null_low=float(np.quantile(nulls, .025)),
            null_high=float(np.quantile(nulls, .975)), below=float(np.mean(np.array(nulls) < t)))
    return out


def graph(voynich, panel):
    rows = [(r["key"], r) for r in voynich]
    band = sorted(r["room"]["t"] for r in panel)
    W, L, Ri, Top, step = 900, 190, 80, 98, 30
    h = step * (len(rows) + 1)
    values = [v for _, r in rows for v in (r["room"]["low"], r["room"]["high"], r["room"]["null_low"])]
    values += [band[0], band[-1], *(r["room"]["high"] for _, r in rows)]
    lo, hi = np.floor(min(values) * 5) / 5, np.ceil(max(values) * 5) / 5
    height = Top + h + 112
    svg = G.Svg(W)
    svg.text(16, 26, "The last word's length against room: too few lines to tell", size=16, weight="bold")
    svg.text(16, 47, "T = paragraph-final D in the roomiest third minus the tightest third. Lines are 95% page "
                     "intervals.")
    G.legend(svg, W - Ri, 68, [("Observed", G.SERIES[0]), ("Word drawn with no regard to room", G.SERIES[-1])])
    def X(v):
        return L + (v - lo) / (hi - lo) * (W - L - Ri)
    for v in G.nice_ticks(lo, hi):
        svg.line(X(v), Top, X(v), Top + h, G.GRID)
        svg.text(X(v), Top + h + 15, f"{v:g}", size=11, anchor="middle", tabular=True)
    svg.text((L + W - Ri) / 2, Top + h + 32, "T (line SDs)", size=12, anchor="middle")
    svg.line(X(0), Top, X(0), Top + h, G.INK_SOFT, 1)
    for i, (key, r) in enumerate(rows):
        y = Top + step * i + step / 2
        m = r["room"]
        svg.text(L - 9, y + 4, key.replace("-", " "), anchor="end", size=11)
        svg.line(X(m["null_low"]), y + 6, X(m["null_high"]), y + 6, G.SERIES[-1], 2)
        G.marker(svg, "circle", X(m["null"]), y + 6, G.SERIES[-1], f"{key} word ignores room: {m['null']:+.3f}")
        svg.line(X(m["low"]), y - 6, X(m["high"]), y - 6, G.SERIES[0], 2)
        G.marker(svg, "circle", X(m["t"]), y - 6, G.SERIES[0], f"{key}: {m['t']:+.3f}")
        svg.text(W - 16, y + 4, f"{m['t']:+.3f}", anchor="end", size=11, tabular=True)
    y = Top + step * len(rows) + step / 2
    svg.text(L - 9, y + 4, "21 manuscripts, T", anchor="end", size=11)
    for v in band:
        svg.line(X(v), y - 6, X(v), y + 6, G.SERIES[-1], 2)
    svg.text(W - 16, Top - 8, "T", anchor="end", size=11, weight="bold")
    total = G.footnote(svg, ["ZL3b-n, IT2a-n", "T652 panel", "t716_observed.py"], G.host_specs(), ["Every Voynich "
                       "section failed the power gate."], Top + h + 46,
                       repo_url="https://github.com/nmoinvaz/voynich-log")
    (OUT / "t716.svg").write_text(svg.finish(total))


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|---" + "|---:" * (len(head) - 1) + "|",
            *("| " + " | ".join(map(str, r)) + " |" for r in rows), ""]


def tables(results):
    md = ["# T716 tables", ""]
    for name, title in (("room", "Room as registered"), ("before", "Room before the last word (beside)")):
        md += [f"## {title}", ""]
        md += table(["Text", "Used", "Pages", "Left out", "D, used", "D tight", "D middle", "D roomy", "T", "Low",
                     "High", "rho"],
                    [[r["key"], r["lines"], r["pages"], r["left"], f"{r['d']:+.3f}",
                      *(f"{v:+.3f}" for v in r[name]["d_by"]),
                      *(f"{r[name][k]:+.3f}" for k in ("t", "low", "high", "rho"))] for r in results])
        md += [f"## {title}: a word drawn with no regard to the line", ""]
        md += table(["Text", "Observed T", "θ=0 mean", "2.5%", "97.5%", "Draws below observed", "Tight cut",
                     "Roomy cut", "Lines tight/middle/roomy"],
                    [[r["key"], f"{r[name]['t']:+.3f}",
                      *(f"{r[name][k]:+.3f}" for k in ("null", "null_low", "null_high")), f"{r[name]['below']:.1%}",
                      *(f"{v:.3f}" for v in r[name]["cuts"]), "/".join(map(str, r[name]["n"]))] for r in results])
    return "\n".join(md)


def main(repo, dl):
    R.fixture()
    results = [measure(t) for t in R.voynich(repo, dl)]
    panel = [measure(t) for t in R.manuscripts(dl)]
    (OUT / "observed.json").write_text(json.dumps(results + panel, indent=1) + "\n")
    text = tables(results + panel)
    (OUT / "tables.md").write_text(text)
    graph(results, panel)
    print(text)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[4]))
