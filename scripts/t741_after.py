"""T741, added after the result: a second ZL reader, the lean with every line's last gap removed, and marks per gap
on paragraph-final lines.
Usage: t741_after.py REPO BIBLES SCRIPTS DL"""
import json
from pathlib import Path
from random import Random
import re
from statistics import fmean
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t741_edges as edges
from t727_joins import row, table


def second_reader(path):
    """Recto and verso mark excesses from ZL's raw paragraph lines."""
    out = {"r": [], "v": []}
    for raw in open(path, encoding="utf-8"):
        m = re.match(r"<(f\w+)\.\d+,[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m or not edges.ordinary(m[1]):
            continue
        text = re.sub(r"\[([^:\]]*)[^\]]*\]", r"\1", m[2])
        flags = []
        for piece in text.split("<->"):
            piece = re.sub(r"<[^>]*>|[{}]", "", piece).strip(" .,")
            groups = [re.split(",", g) for g in piece.split(".") if g]
            good = [all(re.fullmatch("[a-z]+", w) for w in g) for g in groups]
            for i, group in enumerate(groups):
                if i and good[i] and good[i-1]:
                    flags.append(False)
                if good[i]:
                    flags += [True]*(len(group)-1)
        if len(flags) > 1:
            out[m[1][-1]] += [j/(len(flags)-1)-.5 for j, flag in enumerate(flags) if flag]
    return out


def without_last(pages):
    """The same pages with each line's last gap dropped and positions taken over the gaps left."""
    out = []
    for p in pages:
        lines = [(i, [j in set(p["marked"]) for j in range(start, end-1)])
                 for i, (start, end) in enumerate(p["spans"])]
        made = edges.make_page(p["name"], lines, None, None)
        if made:
            out.append(made)
    return out


def final_keys(path):
    """Loci that end a paragraph, by T735's position rule."""
    _, loci = edges.iv.read(path)
    loci = [r for r in loci if r["ltype"].startswith("P")]
    return {(r["page"], r["num"]) for i, r in enumerate(loci)
            if "Final" in edges.prior.positions(loci, i)}


def final_lines(pages, finals):
    """Each page with a flag per gap for lying on a paragraph-final line."""
    for p in pages:
        flag = np.zeros(len(p["pos"]), dtype=bool)
        for key, (start, end) in zip(p["keys"], p["spans"]):
            flag[start:end] = key in finals
        yield dict(p, final=flag)


def main(argv):
    repo, dl = Path(argv[1]), Path(argv[4])
    saved = json.loads((edges.ROOT / "observed.json").read_text())["cells"]
    data = edges.load(repo, dl)
    print("# T741 · Added after the result")

    mine = second_reader(repo / "voynich_20261028/data/ZL3b-n.txt")
    theirs = saved["ZL All"]["position"]
    table("Second ZL reader, without T727 or T735 code", "Reader Recto-marks Verso-marks D Pooled")
    r, v = mine["r"], mine["v"]
    row("second", len(r), len(v), f"{fmean(r)-fmean(v):+.4f}", f"{fmean(r+v):+.4f}")
    row("registered", theirs["sides"]["recto_marks"], theirs["sides"]["verso_marks"], f"{theirs['D']['point']:+.4f}",
        f"{theirs['Pooled']['point']:+.4f}")

    table("Last gap removed from every line", "Reading Sample Pages Marks Statistic Value Low High")
    for name in edges.READINGS:
        short = without_last(data[name])
        for sample in edges.SAMPLES:
            chosen = short if sample == "All" else [
                p for p in short if p["name"] in {q["name"] for q in edges.subset(data[name], sample)}]
            values = edges.intervals(edges.totals(chosen, "pos", [p["marked"] for p in chosen]))
            for stat, (point, lo, hi) in zip(("D", "Pooled"), values):
                row(name, sample, len(chosen), sum(len(p["marked"]) for p in chosen), stat, f"{point:+.4f}",
                    f"{lo:+.4f}", f"{hi:+.4f}")

    table("Marks per gap on paragraph-final lines, same exchange",
          "Reading Lines Sample Marks Expected Ratio Low High p")
    sources = {"ZL": repo / "voynich_20261028/data/ZL3b-n.txt", "GC": dl / "ivtff/GC2a-n.txt"}
    for name in edges.READINGS:
        finals = final_keys(sources[name])
        pages = list(final_lines(data[name], finals))
        bottom = [dict(p, final=p["final"] & p["bottom"]) for p in pages]
        other = [dict(p, final=p["final"] & ~p["bottom"]) for p in pages]
        for role, chosen in (("all-final", pages), ("page-bottom", bottom), ("other-final", other)):
            for sample in edges.SAMPLES:
                names = {q["name"] for q in edges.subset(data[name], sample)}
                part = [p for p in chosen if p["name"] in names]
                obs = np.array([p["final"][p["marked"]].sum() for p in part], dtype=float)
                expected = np.array([len(p["marked"])*p["final"].mean() for p in part])
                rng = Random(edges.SEED)
                sims = sum(np.array([p["final"][rng.sample(range(len(p["pos"])), len(p["marked"]))].sum()
                                     for _ in range(edges.EXCHANGES)]) for p in part)
                take = edges.draws(len(part))
                lo, hi = np.percentile(obs[take].sum(axis=1)/expected[take].sum(axis=1), [2.5, 97.5])
                seen, mean = obs.sum(), expected.sum()
                p_two = (1+np.sum(np.abs(sims-mean) >= abs(seen-mean)-1e-9))/(1+edges.EXCHANGES)
                row(name, role, sample, int(seen), f"{mean:.1f}", f"{seen/mean:.3f}", f"{lo:.3f}", f"{hi:.3f}",
                    f"{p_two:.4f}")

    table("Line length and marked lines by position, lines with two or more gaps",
          "Reading Lines Count Mean-gaps With-a-mark")
    for name in edges.READINGS:
        finals = final_keys(sources[name])
        found = {True: [], False: []}
        for p in data[name]:
            marked = set(p["marked"])
            for key, (start, end) in zip(p["keys"], p["spans"]):
                found[key in finals].append((end-start, any(j in marked for j in range(start, end))))
        for final, label in ((True, "paragraph-final"), (False, "other")):
            sizes, has = zip(*found[final])
            row(name, label, len(sizes), f"{fmean(sizes):.2f}", f"{fmean(has):.1%}")


if __name__ == "__main__":
    main(sys.argv)
