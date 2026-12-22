"""T610: results/t610/t610.md and t610.svg from arms.jsonl, control.json and T587's stored rows.
Usage: t610_report.py"""
import collections, json, statistics, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data_graphs as G  # noqa: E402

OUT, T587 = HERE.parent / "results" / "t610", HERE.parent / "results" / "t587"
TEXTS = dict(t580="T580 B 900", t535="T535 B 610", naibbe="Naibbe")
DECIDING = ("a", "b3", "b10", "c3", "c10")
LABELS = {"true": "true splits", "mdl": "mdl blind", "crib100": "crib-100", "a": "a", "b3": "b, m=3", "b10": "b, m=10", "c3": "c, m=3", "c10": "c, m=10", "oracle": "oracle (beside)"}
ORDER = ("true", "mdl", "crib100") + DECIDING + ("oracle",)


def load(path):
    return [json.loads(x) for x in path.read_text().splitlines()]


def rows():
    """(text, arm) -> {seed: row}: this run's arms and references, plus T587's stored true, mdl and crib-100."""
    ours, stored = collections.defaultdict(dict), collections.defaultdict(dict)
    for r in load(OUT / "arms.jsonl"): ours[r["text"], r["arm"]][r["seed"]] = r
    for r in load(T587 / "solve.jsonl"):
        if r["arm"] in ("true", "mdl", "crib100"): stored[r["text"], r["arm"]][r["seed"]] = r
    return ours, stored


def acc(ours, stored, text, arm):
    """Accuracy on all words per seed: T587's stored value for its references, else this run's."""
    if (text, arm) in stored: return {s: r["acc"] for s, r in sorted(stored[text, arm].items())}
    return {s: r["acc_all"] for s, r in sorted(ours.get((text, arm), {}).items())}


def verdict(med):
    best = max(med[a] for a in DECIDING)
    if best >= .60: return "Favored"
    if best >= .30: return "Partial"
    if all(med[a] < .20 for a in DECIDING): return "Refuted"
    return "Undecided"


def graph(ours, stored):
    x, y, w, row, n = 150, 76, 560, 36, len(DECIDING) + 1
    arms = DECIDING + ("oracle",)
    svg = G.Svg(820)
    G.caption(svg, 16, 22, "T610: letters read per arm", "median of 3 solver seeds, all words; dashed lines are T587's T580 B values")
    h = row * n
    xmap, ymap = G.axes(svg, x, y, w, h, (0.0, 1.0), (0.0, float(n)), "accuracy (share of letters read right, higher is better)", "arm",
                        xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: "\u00a0" * 15)
    for i in range(1, n): svg.line(x, y + row * i, x + w, y + row * i, G.GRID)
    for arm, label, anchor, dx in (("mdl", "mdl", "end", -4), ("crib100", "crib-100", "start", 4), ("true", "true splits", "end", -4)):
        v = statistics.median(acc(ours, stored, "t580", arm).values()); px = xmap(v)
        svg.add(f'<line x1="{px:.1f}" y1="{y - 16:.1f}" x2="{px:.1f}" y2="{y + h:.1f}" stroke="{G.INK_SOFT}" stroke-width="1.5" stroke-dasharray="4 3"/>')
        svg.text(px + dx, y - 8, f"{label} {v:.3f}", size=11, fill=G.INK, anchor=anchor)
    for i, arm in enumerate(arms):
        cy = y + row * (i + .5)
        svg.text(x - 8, cy + 4, LABELS[arm], size=11, fill=G.INK, anchor="end")
        for k, (text, name) in enumerate(TEXTS.items()):
            vals = acc(ours, stored, text, arm); v = statistics.median(vals.values())
            G.marker(svg, "circle", xmap(v), cy + (k - 1) * 9, G.SERIES[k],
                     f"{name}, arm {arm}: median {v:.3f}; seeds " + ", ".join(f"{a:.3f}" for a in vals.values()))
    G.legend(svg, x + w, 22, [(name, G.SERIES[k]) for k, name in enumerate(TEXTS.values())])
    G.better_hint(svg, x, y, w, h, "axis")
    body = y + h + 40
    height = G.footnote(svg, ["scripts/t610_solve.py", "solver/ (T347 Rust annealer), 1M moves x 128 restarts, order 5"], G.host_specs(), [], body,
                        "https://github.com/nmoinvaz/voynich-log")
    (OUT / "t610.svg").write_text(svg.finish(height))


def main(notes):
    ours, stored = rows()
    meds = {(t, a): statistics.median(acc(ours, stored, t, a).values()) for t in TEXTS for a in ORDER if acc(ours, stored, t, a)}
    med580 = {a: meds["t580", a] for a in DECIDING}
    md = ["# T610: does keeping wrong splits from steering the key let the solver read?", "", notes.strip(), "",
          "## Median accuracy on all words, arm x text", "", "Accuracy: a letter counts only where its word's split equals the true split (T587's metric). Median of solver seeds 0-2.", "",
          "| Arm | " + " | ".join(TEXTS.values()) + " |", "|---|" + "---:|" * len(TEXTS)]
    for a in ORDER:
        cells = [f"{meds[t, a]:.3f}" if (t, a) in meds else "-" for t in TEXTS]
        md.append(f"| {LABELS[a]} | " + " | ".join(cells) + " |")
    md += ["", "true splits, mdl blind and crib-100 are T587's stored rows for T580 and T535. Naibbe's true and mdl rows are from this run; it has no crib arm.",
           "", "![accuracy per arm](t610.svg)", "", f"## Verdict (T580 B decides): **{verdict(med580)}**", "",
           f"Best deciding arm: {LABELS[max(med580, key=med580.get)]}, {max(med580.values()):.3f}. Bars: .60 favored, .30 partial, every arm under .20 refuted.", "",
           "## Every arm x text x seed", "",
           "Fit words: share of word tokens whose every unit got a letter from the fit stream. Split: share split as the cipher did. "
           "Ceiling: best accuracy any key could reach over the same splits and keyed units. Split ceiling: letters in rightly split words. Windows: whole 5-letter windows in the fit stream.", "",
           "| Text | Arm | Seed | Fit words | Split, fit words | Split, all | Acc, fit words | Acc, all | Ceiling | Split ceiling | Windows | Keyed units |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for t, name in TEXTS.items():
        for a in ("true", "mdl") + DECIDING + ("oracle",):
            for s, r in sorted(ours.get((t, a), {}).items()):
                md.append(f"| {name} | {a} | {s} | {r['fit_words']:.3f} | {r['split_fit']:.3f} | {r['split_all']:.3f} | {r['acc_fit']:.3f} | {r['acc_all']:.3f} | "
                          f"{r['ceiling']:.3f} | {r['split_ceiling']:.3f} | {r['windows']:.3f} | {r['keyed']} |")
    ctl = json.loads((OUT / "control.json").read_text())
    md += ["", "## Controls (run first)", "", "| Control | Result | Verdict |", "|---|---|---|"]
    for c in ctl["controls"]:
        if "expected" in c: got = f"{c['unknown']} unknown of {c['tokens']} tokens; ids -1 and -2, both binaries, give the sum over whole windows"
        elif "sha256_new" in c: got = (f"{c['tokens']:,} tokens, {c['ids_minus1']:,} of id -1, {c['ids_minus2']} of id -2; {c['stdout_bytes']:,} bytes of stdout, "
                                       f"sha256 {c['sha256_new'][:12]} and {c['sha256_base'][:12]}")
        else: got = f"accuracy {c['acc']:.4f}" + (f", T587 stored {c['t587']:.4f}" if "t587" in c else f", bar {c['bar']}")
        md.append(f"| {c['control']} | {got} | {'pass' if c['passed'] else 'FAIL'} |")
    md += ["", "| Binary | sha256 |", "|---|---|", f"| new | {ctl['binaries']['new'][:16]} |", f"| anneal.base | {ctl['binaries']['base'][:16]} |"]
    # mdl reruns against T587's stored rows
    off = [(t, s, stored[t, "mdl"][s]["acc"], r["acc_all"]) for (t, a), v in ours.items() if a == "mdl" and (t, "mdl") in stored
           for s, r in v.items() if abs(stored[t, "mdl"][s]["acc"] - r["acc_all"]) > 1e-12]
    n = sum(len(v) for (t, a), v in ours.items() if a == "mdl" and (t, "mdl") in stored)
    md += ["", f"mdl reruns equal to T587's stored accuracy: {n - len(off)} of {n}." + "".join(f" {t} seed {s}: stored {a:.4f}, here {b:.4f}." for t, s, a, b in off)]
    (OUT / "t610.md").write_text("\n".join(md) + "\n")
    graph(ours, stored)
    print("\n".join(md[:30]))


if __name__ == "__main__":
    main((OUT / "notes.md").read_text() if (OUT / "notes.md").exists() else "")
