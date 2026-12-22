"""T642: tables, verdict and graph from results/t642/scores.jsonl and control.json. Usage: t642_report.py"""
import collections, json, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as G  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "results/t642"
TEXTS = dict(t580="T580 B", t535="T535 B")
ARMS = dict(mdl="mdl", a="a (drop unsure)", b3="b, m=3", b10="b, m=10", c3="c, m=3", c10="c, m=10", oracle="oracle splits",
            true="true splits (reference)")


def margin(found, best):
    """The found key's lead over the best key, as a share of the found score's size."""
    return (found - best) / abs(found)


def kind(found, best):
    return "search" if best > found else ("model" if margin(found, best) > .02 else "neither")


def verdict(n, total):
    return "search at fault" if 3 * n["search"] >= 2 * total else "model at fault" if 3 * n["model"] >= 2 * total else "mixed"


def count(rows, key="best_ts"):
    return collections.Counter(kind(r["found_ts"], r[key]) for r in rows)


def graph(rows):
    x, y, w, row = 160, 70, 540, 48
    h = row * len(ARMS)
    svg = G.Svg(860)
    G.caption(svg, 16, 22, "T642: the true-letter key's score against the found key's", "one mark per solver seed; shaded: found key wins by under 2% (counts for neither)")
    xmap, ymap = G.axes(svg, x, y, w, h, (-40.0, 40.0), (0.0, float(len(ARMS))), "best key score minus found key score (% of found score)", "arm",
                        xfmt=lambda v: f"{v:+.0f}%" if v else "0", yfmt=lambda v: "\u00a0" * 18)
    svg.add(f'<rect x="{xmap(-2):.1f}" y="{y}" width="{xmap(0) - xmap(-2):.1f}" height="{h}" fill="{G.GRID}"/>')
    svg.line(xmap(0), y, xmap(0), y + h, G.INK_SOFT)
    for i, (arm, label) in enumerate(ARMS.items()):
        top = y + row * i
        if i: svg.line(x, top, x + w, top, G.GRID)
        svg.text(x - 8, top + row / 2 + 4, label, size=11, fill=G.INK, anchor="end")
        for k, (text, name) in enumerate(TEXTS.items()):
            for r in (r for r in rows if (r["text"], r["arm"]) == (text, arm)):
                v = -100 * margin(r["found_ts"], r["best_ts"])
                G.marker(svg, G.SHAPES[k], xmap(v), top + row / 2 + (k * 2 - 1) * 10 + (r["seed"] - 1) * 4, G.SERIES[k],
                         f"{name}, arm {arm}, seed {r['seed']}: {v:+.2f}%; reads {r['found_acc']:.3f}, best key reads {r['best_acc']:.3f}")
    at = lambda arm, f=.5: y + row * (list(ARMS).index(arm) + f)
    G.callout(svg, xmap(-37.3), at("mdl", .3), "wrong splits: found key wins", dx=50, dy=-4)
    G.callout(svg, xmap(37.5), at("oracle", .3), "right splits, search failed", dx=-20, dy=-34)
    G.callout(svg, xmap(-1.2), at("oracle", .5), "cells that read", dx=40, dy=12)
    lx = x + w
    for k, name in reversed(list(enumerate(TEXTS.values()))):
        svg.text(lx, 22, name, size=11, fill=G.INK, anchor="end")
        G.marker(svg, G.SHAPES[k], lx - 56, 18, G.SERIES[k], name)
        lx -= 82
    G.better_hint(svg, x, y, w, h, "axis", label="truth wins")
    height = G.footnote(svg, ["scripts/t642.py score mode (solver/, order 5)", "found scores from T610 and T587"], G.host_specs(),
                        ["wrong-split arms: 38-48% of the best key's units have no true letter"], y + h + 40, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "t642.svg").write_text(svg.finish(height))


def main():
    rows = [json.loads(l) for l in open(OUT / "scores.jsonl")]; ctl = json.loads((OUT / "control.json").read_text())
    order = list(ARMS)
    rows.sort(key=lambda r: (list(TEXTS).index(r["text"]), order.index(r["arm"]), r["seed"]))
    deciding = [r for r in rows if r["arm"] != "true" and r["found_acc"] < .2]; N = len(deciding); n = count(deciding)
    failed = [r for r in deciding if kind(r["found_ts"], r["best_ts"]) == "model"]
    reading = [r for r in rows if r["found_acc"] >= .95 or (r["arm"] == "oracle" and r["found_ts"] > -2)]
    md = ["# T642: does the best key still outscore the key the search finds?", "",
          f"## Verdict: **{verdict(n, N)}**", "",
          "**The rule was amended after the controls and before any verdict cell was scored** (coordinator's decision on #251): a cell counts as model at fault only if the found key wins by more than 2%. "
          "The registered 1% reading-cell control **failed** and stays failed.", "",
          f"Of the {N} cells that read under .20:", "", "| Cell counts as | Cells | Share |", "|---|---:|---:|"]
    md += [f"| {label} | {n[k]} | {n[k] / N:.1%} |" for k, label in (("search", "Search at fault (best key outscores found)"), ("model", "Model at fault (found wins by > 2%)"), ("neither", "Neither (found wins by 0-2%)"))]
    md += ["", f"The smallest winning margin of a found key among the model-at-fault cells is {min(margin(r['found_ts'], r['best_ts']) for r in failed):.2%}. "
           f"The reading cells' baseline is {min(margin(r['found_ts'], r['best_ts']) for r in reading):.2%} to {max(margin(r['found_ts'], r['best_ts']) for r in reading):.2%}. "
           "The two search cells are oracle-split cells where the search failed.", "",
           "## Margins per arm", "", "Margin = (found - best) / |found|: positive when the found key outscores the best key. Median of seeds 0-2, with the range.", "",
           "| Arm | T580 B margin | T580 B reads / best key reads | T535 B margin | T535 B reads / best key reads |", "|---|---:|---:|---:|---:|"]
    for arm, label in ARMS.items():
        cells = []
        for text in TEXTS:
            rs = [r for r in rows if (r["text"], r["arm"]) == (text, arm)]; m = [margin(r["found_ts"], r["best_ts"]) for r in rs]
            cells += [f"{statistics.median(m):+.2%} ({min(m):+.2%} to {max(m):+.2%})",
                      f"{statistics.median(r['found_acc'] for r in rs):.3f} / {statistics.median(r['best_acc'] for r in rs):.3f}"]
        md.append(f"| {label} | " + " | ".join(cells) + " |")
    md += ["", "![margin per arm](t642.svg)", "", "The graph shows the margin with its sign flipped: best key minus found key.", "",
           "## How far the best key can be trusted", "",
           "In the wrong-split arms 38-48% of keyed units (14-23% of fit tokens) never sit in a rightly split word, so no true letter exists for them. "
           "The best key fills them by glyph overlap. It is therefore **not** the highest-scoring key that keeps every known letter true.", "",
           "Where a found key exists (the T580 reruns), T436's fallback gives those units their found letter instead:", "",
           "| T580 seed 0 | Found | Best key | Fallback key | Fallback's gain, % of found | Found's margin over fallback |", "|---|---:|---:|---:|---:|---:|"]
    fb = [r for r in rows if "fallback_ts" in r and r["arm"] in ("mdl", "a", "b3", "b10", "c3", "c10")]
    md += [f"| {r['arm']} | {r['found_ts']:.4f} | {r['best_ts']:.4f} | {r['fallback_ts']:.4f} | {(r['fallback_ts'] - r['best_ts']) / abs(r['found_ts']):+.1%} | {margin(r['found_ts'], r['fallback_ts']):+.1%} |" for r in fb]
    gains = [(r["fallback_ts"] - r["best_ts"]) / abs(r["found_ts"]) for r in fb]
    t535 = [margin(r["found_ts"], r["best_ts"]) for r in failed if r["text"] == "t535"]; under = sum(m < max(gains) for m in t535)
    low = sum(m < min(gains) for m in t535)
    md += ["", f"The fallback adds {min(gains):.1%} to {max(gains):.1%} and the found key still wins every one of these cells. "
           f"T535 has no found keys, so the fallback is unmeasured there. {under} of its {len(t535)} model-at-fault cells have margins under {max(gains):.1%}. "
           f"Counting those {under} as neither leaves {n['model'] - under} of {N} ({(n['model'] - under) / N:.1%}), "
           f"{'still' if 3 * (n['model'] - under) >= 2 * N else 'no longer'} two thirds or more. "
           f"At the smallest gain ({min(gains):.1%}), {low} cells fall away and {n['model'] - low} of {N} remain ({(n['model'] - low) / N:.1%}), "
           f"{'still' if 3 * (n['model'] - low) >= 2 * N else 'no longer'} two thirds or more. "
           "Units with no true letter cover fewer fit tokens on T535 (14-18%) than on T580 (18-23%), so the gain there is probably smaller; that is not measured.", "",
           "A search that pins the true letters and places only the other units could score higher still. That was not run (no new searches).", "",
           "## Beside the rule (decide nothing)", "", "| Count over the cells that read under .20 | Search | Model | Neither | Cells |", "|---|---:|---:|---:|---:|"]
    for label, c, total in (("The rule", n, N), ("T610's ceiling key in place of the best key", count(deciding, "ceiling_ts"), N),
                            ("Without the oracle cells", count([r for r in deciding if r["arm"] != "oracle"]), sum(r["arm"] != "oracle" for r in deciding)),
                            ("T580 B only", count([r for r in deciding if r["text"] == "t580"]), sum(r["text"] == "t580" for r in deciding)),
                            ("T535 B only", count([r for r in deciding if r["text"] == "t535"]), sum(r["text"] == "t535" for r in deciding))):
        md.append(f"| {label} | {c['search']} | {c['model']} | {c['neither']} | {total} |")
    ob = sum(r["best_obj"] > r["found_ts"] for r in deciding)
    md += ["", f"On the annealer's full objective (letter model less the letter-share penalty) the best key beats the stored letter-model score, and so the found key's objective, in {ob} of {N} cells: the same two. "
           "The model side cannot be counted on the objective without found keys. In the six wrong-split reruns:", "",
           "| T580 seed 0 | Found objective | Best key objective | Margin |", "|---|---:|---:|---:|"]
    md += [f"| {r['arm']} | {r['found_obj']:.4f} | {r['best_obj']:.4f} | {margin(r['found_obj'], r['best_obj']):+.1%} |" for r in fb]
    md += ["", "## Controls", "", "| Rerun of | Stored solve_score | Rerun | Score mode on its key | Result |", "|---|---:|---:|---:|---|"]
    md += [f"| {r['text']} {r['arm']} seed {r['seed']} | {r['stored']:.10f} | {r['rerun']:.10f} | {r['score_mode']:.10f} | {'pass' if r['passed'] else 'FAIL'} |" for r in ctl["reruns"]]
    fixed = {(r["text"], r["arm"], r["seed"]): r for r in rows}
    md += ["", "| Oracle reading cell (1% limit) | Found | Best as first committed | Gap | Best, lookup fixed | Gap | Result |", "|---|---:|---:|---:|---:|---:|---|"]
    for r in ctl["reading"]:
        b = fixed[r["text"], r["arm"], r["seed"]]["best_ts"]
        md.append(f"| {r['text']} seed {r['seed']} | {r['found_ts']:.4f} | {r['best_ts']:.4f} | {r['gap']:.2%} | {b:.4f} | {abs(margin(r['found_ts'], b)):.2%} | FAIL |")
    md += ["", "The first gaps came from a bug: the best key folded v to u, which the model keeps apart. The rest is the found key fitting rare units (`diag.log`).", "",
           "## Every arm x text x seed", "",
           "Scores are the letter model's log probability per 5-letter window. Reads: share of all words' letters read right. Counts: whether the cell is in the verdict, and for which side.", "",
           "| Text | Arm | Seed | Windows | Best key | Found key | Best - found | Margin | Found reads | Best reads | Counts |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for r in rows:
        c = kind(r["found_ts"], r["best_ts"]) if r in deciding else "not counted"
        md.append(f"| {TEXTS[r['text']]} | {r['arm']} | {r['seed']} | {r['windows']} | {r['best_ts']:.4f} | {r['found_ts']:.4f} | {r['best_ts'] - r['found_ts']:+.4f} | "
                  f"{margin(r['found_ts'], r['best_ts']):+.2%} | {r['found_acc']:.3f} | {r['best_acc']:.3f} | {c} |")
    (OUT / "t642.md").write_text("\n".join(md) + "\n")
    graph(rows)
    print("\n".join(md[:md.index("## Every arm x text x seed")]))


if __name__ == "__main__":
    main()
