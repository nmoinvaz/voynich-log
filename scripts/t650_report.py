"""T650: tables, verdict and graph from results/t650/control.jsonl, cells.jsonl and T642's scores. Usage: t650_report.py"""
import collections, json, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as G  # noqa: E402

RESULTS = Path(__file__).resolve().parent.parent / "results"
OUT = RESULTS / "t650"
TEXTS = dict(t580="T580 B", t535="T535 B")
ARMS = dict(mdl="mdl", a="a (drop unsure)", b3="b, m=3", b10="b, m=10", c3="c, m=3", c10="c, m=10")


def rows_of(path):
    return [json.loads(l) for l in open(path)]


def margin(found, key):
    """The found key's lead over the other key, as a share of the found score's size."""
    return (found - key) / abs(found)


def count(rows, field="ts"):
    return collections.Counter("search" if r[field] > r["found_ts"] else ("model" if margin(r["found_ts"], r[field]) > .02 else "neither") for r in rows)


def verdict(n):
    return "model at fault" if n["model"] >= 24 else "search at fault" if n["search"] >= 24 else "mixed"


def graph(rows):
    x, y, w, row = 130, 70, 570, 52
    h = row * len(ARMS)
    lo = min(0.0, min(min(margin(r["found_ts"], r["ts"]) for r in rows) * 100 // 10 * 10, -10.0))
    svg = G.Svg(820)
    G.caption(svg, 16, 22, "T650: the found key's lead over the true-letter key", "one mark per seed; grey: T642's glyph-overlap fill, colored: pinned search; shaded: 0-2%")
    xmap, ymap = G.axes(svg, x, y, w, h, (lo, 40.0), (0.0, float(len(ARMS))), "found score minus key score (% of found score; lower is better for the true letters)", "arm",
                        xfmt=lambda v: f"{v:+.0f}%" if v else "0", yfmt=lambda v: "\u00a0" * 16)
    svg.add(f'<rect x="{xmap(0):.1f}" y="{y}" width="{xmap(2) - xmap(0):.1f}" height="{h}" fill="{G.GRID}"/>')
    svg.line(xmap(0), y, xmap(0), y + h, G.INK_SOFT)
    old_color = G.SERIES[-1]
    for i, (arm, label) in enumerate(ARMS.items()):
        top = y + row * i
        if i: svg.line(x, top, x + w, top, G.GRID)
        svg.text(x - 8, top + row / 2 + 4, label, size=11, fill=G.INK, anchor="end")
        for k, (text, name) in enumerate(TEXTS.items()):
            for r in (r for r in rows if (r["text"], r["arm"]) == (text, arm)):
                cy = top + row / 2 + (k * 2 - 1) * 11 + (r["seed"] - 1) * 6
                new, old = 100 * margin(r["found_ts"], r["ts"]), 100 * margin(r["found_ts"], r["best_ts"])
                svg.line(xmap(new), cy, xmap(old), cy, G.GRID)
                G.marker(svg, G.SHAPES[k], xmap(old), cy, old_color, f"{name}, arm {arm}, seed {r['seed']}: T642 fill {old:+.2f}%")
                G.marker(svg, G.SHAPES[k], xmap(new), cy, G.SERIES[k], f"{name}, arm {arm}, seed {r['seed']}: pinned search {new:+.2f}%")
    for pick, word, dx in ((min, "min", -16), (max, "max", 24)):
        r = pick(rows, key=lambda r: margin(r["found_ts"], r["ts"]))
        k = list(TEXTS).index(r["text"]); v = margin(r["found_ts"], r["ts"])
        G.callout(svg, xmap(100 * v), y + row * list(ARMS).index(r["arm"]) + row / 2 + (k * 2 - 1) * 11 + (r["seed"] - 1) * 6, f"{word} {v:+.1%}", dx=dx, dy=0)
    lx = x + w
    for label, shape, color in reversed([("T580 B", G.SHAPES[0], G.SERIES[0]), ("T535 B", G.SHAPES[1], G.SERIES[1]), ("T642 fill", G.SHAPES[0], old_color)]):
        svg.text(lx, 22, label, size=11, fill=G.INK, anchor="end")
        G.marker(svg, shape, lx - 68, 18, color, label)
        lx -= 92
    G.better_hint(svg, x, y, w, h, "axis", label="truth wins", reverse=True)
    height = G.footnote(svg, ["scripts/t650.py (solver/, 1M moves x 128 restarts, order 5)", "found scores from T610"], G.host_specs(), [], y + h + 40,
                        "https://github.com/nmoinvaz/voynich-log")
    (OUT / "t650.svg").write_text(svg.finish(height))


def main():
    old = {(r["text"], r["arm"], r["seed"]): r for r in rows_of(RESULTS / "t642/scores.jsonl")}
    control = rows_of(OUT / "control.jsonl")
    rows = [r for r in control + rows_of(OUT / "cells.jsonl") if r["mode"] == "pinned" and r["arm"] in ARMS]
    for r in rows:
        o = old[r["text"], r["arm"], r["seed"]]
        r.update(best_ts=o["best_ts"], best_acc=o["best_acc"], best_obj=o["best_obj"], found_obj=o["found_obj"])
    rows.sort(key=lambda r: (list(TEXTS).index(r["text"]), list(ARMS).index(r["arm"]), r["seed"]))
    assert len({(r["text"], r["arm"], r["seed"]) for r in rows}) == len(rows) == 36
    n = count(rows); ms = [margin(r["found_ts"], r["ts"]) for r in rows]
    md = ["# T650: does a key that keeps every true letter still lose?", "", f"## Verdict: **{verdict(n)}**", "",
          f"The found key outscores the pinned key by more than 2% in {n['model']} of 36 cells; the bar is 24. The smallest margin is {min(ms):+.2%}, the median {statistics.median(ms):+.2%}.", "",
          "| Cells | Model at fault (margin > 2%) | Search at fault (pinned outscores found) | Neither (0-2%) | Total |", "|---|---:|---:|---:|---:|"]
    for label, rs in [("Pooled", rows)] + [(name, [r for r in rows if r["text"] == t]) for t, name in TEXTS.items()]:
        c = count(rs); md.append(f"| {label} | {c['model']} | {c['search']} | {c['neither']} | {len(rs)} |")
    md += ["", "## Controls (run first)", "", "| Control | Cell | Value | Result |", "|---|---|---|---|"]
    md += [f"| {name} | {cell} | {value} | {result} |" for result, name, cell, value in
           (tuple(s.strip() for s in line.split("|")) for line in (OUT / "control.log").read_text().splitlines() if line.startswith(("pass |", "FAIL |")))]
    md += ["", "The true-splits cell has no free unit, so it ran 0 moves: it tests the fixed ids, not the search.", "",
           "Added after the run, not in the plan: T642 reran no T535 cell, so two were rerun open to check the stored scores the margins are taken on (scripts/t650_check.py).", "",
           "| Cell | Rerun | Stored | Found objective | Pinned objective |", "|---|---:|---:|---:|---:|"]
    pinned = {(r["text"], r["arm"], r["seed"]): r for r in rows}
    for r in rows_of(OUT / "check.jsonl"):
        assert abs(r["ts"] - r["found_ts"]) < 1e-9
        md.append(f"| {TEXTS[r['text']]} {r['arm']} seed {r['seed']} | {r['ts']:.10f} | {r['found_ts']:.10f} | {r['obj']:.4f} | {pinned[r['text'], r['arm'], r['seed']]['obj']:.4f} |")
    md += ["", "## Margins per arm", "", "margin = (found - key) / |found|, positive when the found key outscores it. Median of seeds 0-2.", "",
           "| Arm | T580 B pinned | T580 B T642 fill | T580 B reads, found / pinned | T535 B pinned | T535 B T642 fill | T535 B reads, found / pinned |",
           "|---|---:|---:|---:|---:|---:|---:|"]
    for arm, label in ARMS.items():
        out = []
        for t in TEXTS:
            rs = [r for r in rows if (r["text"], r["arm"]) == (t, arm)]; med = lambda f: statistics.median(f(r) for r in rs)
            out += [f"{med(lambda r: margin(r['found_ts'], r['ts'])):+.1%}", f"{med(lambda r: margin(r['found_ts'], r['best_ts'])):+.1%}",
                    f"{med(lambda r: r['found_acc']):.3f} / {med(lambda r: r['acc']):.3f}"]
        md.append(f"| {label} | " + " | ".join(out) + " |")
    md += ["", "![found key's lead per arm](t650.svg)", "", "## What the pinned search added over T642's fill", "", "| Text | Gain over T642's best key, % of found: smallest | median | largest |", "|---|---:|---:|---:|"]
    for t, name in TEXTS.items():
        g = [(r["ts"] - r["best_ts"]) / abs(r["found_ts"]) for r in rows if r["text"] == t]
        md.append(f"| {name} | {min(g):+.1%} | {statistics.median(g):+.1%} | {max(g):+.1%} |")
    known = [r for r in rows if r["found_obj"] is not None]
    md += ["", "## Beside the rule: the full objective", "",
           "The annealer maximizes the letter model less the letter-share penalty. Found keys' objectives are known for the six T642 reruns only. "
           f"The pinned key's objective beats the stored letter-model score, and so the found key's objective, in {sum(r['obj'] > r['found_ts'] for r in rows)} of 36.", "",
           "| T580 seed 0 | Found objective | Pinned objective | Margin |", "|---|---:|---:|---:|"]
    md += [f"| {r['arm']} | {r['found_obj']:.4f} | {r['obj']:.4f} | {margin(r['found_obj'], r['obj']):+.1%} |" for r in known]
    beat = [r for r in rows if r["obj"] > r["found_ts"]]  # the found objective is at most the found score
    wins = {(r["text"], r["arm"], r["seed"]) for r in beat} | {(r["text"], r["arm"], r["seed"]) for r in known if r["obj"] > r["found_obj"]}
    lost = [r for r in known if r["obj"] <= r["found_obj"]]
    md += ["", f"So on the objective the pinned key beats the found key in at least {len(wins)} of 36 cells ({sum(k[0] == 't535' for k in wins)} on T535 B), "
           f"loses in {len(lost)}, and cannot be compared in {36 - len(wins) - len(lost)}, which have no stored found objective. "
           "T436 judged search against model on this objective; the rule here uses the letter-model score. "
           "On T580 B seed 0 the two differ because the found keys carry a much larger letter-share penalty than the pinned keys.", "",
           "## What this does and does not show", "",
           "- Where the pinned key beats the found key on the objective, the search missed a key that was better by its own measure. The open search could have returned that key.",
           "- It does **not** show that a better search would read the text. A wrong key may score higher still.",
           "- Where the found key wins, the model prefers it over the pinned keys the search reached, not over every key that keeps the true letters.",
           "- T642's fill scored far below the pinned search, so its margins overstated the model's share, on T580 B as well as on T535 B."]
    md += ["", "## All 36 cells", "", "Scores are the letter model's log probability per 5-letter window. Free: keyed units with no true letter, and their share of fit tokens.", "",
           "| Text | Arm | Seed | Free units | Free tokens | Found | Pinned | T642 best | Margin | Found reads | Pinned reads |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    md += [f"| {TEXTS[r['text']]} | {r['arm']} | {r['seed']} | {r['free']} of {r['keyed']} | {r['free_tokens']:.1%} | {r['found_ts']:.4f} | {r['ts']:.4f} | {r['best_ts']:.4f} | "
           f"{margin(r['found_ts'], r['ts']):+.2%} | {r['found_acc']:.3f} | {r['acc']:.3f} |" for r in rows]
    (OUT / "t650.md").write_text("\n".join(md) + "\n")
    graph(rows)
    print("\n".join(md[:md.index("## All 36 cells")]))


if __name__ == "__main__":
    main()
