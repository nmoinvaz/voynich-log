"""T677 scores for the texts that passed the power gate, and the Voynich control. See results/t677/plan.md.
Usage: t677_score.py REPO BIBLES WORK DL"""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import json
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t389_panel as panel
import t677_gate as gating
import t658_pairs as t658
import t658_screen as screen
from t677_prep import TEXTS

ROOT = gating.ROOT
T658_TABLES = t658.ROOT / "tables.md"
SEVEN = [("y", "o"), ("y", "d"), ("o", "q"), ("d", "q"), ("s", "q"), ("q", "ch"), ("q", "sh")]
OWN_TIMM = "Timm (own lines)"


def score(text, pairs):
    gating.name_classes(text)
    paras = text["paras"]
    expected = screen.means(paras)
    ref = t658.profile(text["blind"], pairs, expected)
    out = StringIO()
    with redirect_stdout(out):
        result = t658.measure(text["name"], paras, ref, expected)
    rows = [dict(above=t658.NAME[a], below=t658.NAME[b], sign=sign, observed=n, expected=e, bh=q, displaced=hidden)
            for (a, b), (sign, n, e, q, hidden) in result.items()]
    return dict(name=text["name"], stage=text["stage"], eligible=len(rows),
                excess=sum(r["sign"] > 0 for r in rows),
                short=sum(r["sign"] < 0 and not r["displaced"] for r in rows),
                displaced=sum(r["displaced"] for r in rows), pairs=rows, table=out.getvalue())


def same_opening(lines):
    """Lag-one same-opening O/E over all same-page line pairs."""
    pages = {}
    for page, first in lines:
        pages.setdefault(page, []).append(first)
    seen = expected = 0
    for firsts in pages.values():
        n = len(firsts)
        if n < 2:
            continue
        seen += sum(a == b for a, b in zip(firsts, firsts[1:]))
        expected += sum(c * (c - 1) for c in Counter(firsts).values()) / n
    return seen / expected


def openings(repo, bibles, dl):
    panel.setup(repo, bibles, dl)
    out = {}
    for stage, name in [(0, "Voynich")] + TEXTS:
        L = (panel.voynich() if name == "Voynich" else panel.text(name, stage))["L"]
        out[name] = {lang: same_opening([(page, words[0][0]) for lg, page, words, *_ in L if lg == lang])
                     for lang in sorted({line[0] for line in L})}
    return out


def t658_reading(name):
    """T658's printed rows for one reading: pair -> (count, BH-p, pass)."""
    lines = T658_TABLES.read_text().split(f"## {name}\n", 1)[1].splitlines()
    rows = {}
    for line in lines:
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) == 12 and cells[2].isdigit():
            rows[cells[0], cells[1]] = (int(cells[2]), cells[7], cells[9])
        elif rows and not line.startswith("|"):
            break
    return rows


def reproduces(result):
    """Compare one Voynich reading with T658's table."""
    saved = t658_reading(result["name"].split()[1])
    ours = {}
    for line in result["table"].splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) == 12 and cells[2].isdigit():
            ours[cells[0], cells[1]] = (int(cells[2]), cells[7], cells[9])
    return dict(rows=len(ours), saved=len(saved), differ=sum(ours[k] != saved.get(k) for k in ours))


def main(repo, bibles, dl):
    gate = {r["name"]: r for r in json.loads((ROOT / "gate.json").read_text())}
    committed = subprocess.run(["git", "-C", str(ROOT), "show", "HEAD:results/t677/gate.json"],
                               capture_output=True, text=True, check=True).stdout
    if committed != (ROOT / "gate.json").read_text():
        raise SystemExit("commit gate.json before scoring")
    readings = {t["name"]: t for t in gating.voynich(repo, dl)}
    zl = [p["codes"] for p in gate[gating.CONTROL]["pairs"]]
    jobs = [(t, [(c[0], c[1]) for c in zl]) for n, t in readings.items() if n != gating.ALIKE]
    jobs += [(t, [(p["codes"][0], p["codes"][1]) for p in gate[t["name"]]["pairs"]])
             for t in [readings[gating.ALIKE]] + gating.panel() if gate[t["name"]]["passed"]]
    with ProcessPoolExecutor(gating.PROCESSES) as pool:
        order = sorted(range(len(jobs)), key=lambda i: -sum(map(len, jobs[i][0]["paras"])))
        done = {i: pool.submit(score, *jobs[i]) for i in order}
        results = [done[i].result() for i in range(len(jobs))]
    ratios = openings(repo, bibles, dl)

    control = {r["name"]: reproduces(r) for r in results[:3]}
    named = {r["name"]: {(p["above"], p["below"]): p for p in r["pairs"]} for r in results}
    seven = {r["name"]: [named[r["name"]].get(k) for k in SEVEN] for r in results}
    scored = [r for r in results if r["stage"]]
    timm = next((r for r in scored if r["name"] == OWN_TIMM), None)
    if not scored:
        verdict = "none: no text passed"
    elif timm and timm["excess"] >= 7:
        verdict = "shared with a copying generator"
    elif all(r["excess"] < 3 for r in scored):
        verdict = "Voynich-specific against the panel"
    else:
        verdict = "mixed"

    out = ["# T677 · Scores", "", f"Verdict: {verdict}.", "",
           "| Text | Stage | Eligible | Excess pairs | Shortages kept | Shortages displaced |",
           "|---|---:|---:|---:|---:|---:|"]
    out += [f"| {r['name']} | {r['stage'] or '—'} | {r['eligible']} | {r['excess']} | {r['short']} | {r['displaced']} |"
            for r in results]
    out += [f"| {name} | {r['stage']} | — | set aside | — | — |" for name, r in gate.items() if not r["passed"]]
    out += ["", "## Excess pairs", "", "| Text | Above→below (observed / expected) |", "|---|---|"]
    for r in results:
        found = sorted((p for p in r["pairs"] if p["sign"] > 0), key=lambda p: -p["observed"] / p["expected"])
        out.append(f"| {r['name']} | " + (", ".join(
            f"{p['above']}→{p['below']} {p['observed']}/{p['expected']:.1f}" for p in found) or "none") + " |")
    out += ["", "## T658's seven, in the texts written in EVA", "",
            "Observed/expected. `*` passes as an excess. `—` is not eligible.", "",
            "| Text | " + " | ".join(f"{a}→{b}" for a, b in SEVEN) + " |", "|---|" + "---:|" * len(SEVEN)]
    for name, cells in seven.items():
        if name.startswith(("Voynich", "Timm", "Naibbe")):
            out.append(f"| {name} | " + " | ".join(
                f"{p['observed'] / p['expected']:.2f}{'*' if p['sign'] > 0 else ''}" if p else "—"
                for p in cells) + " |")
    out += ["", "## Same-opening O/E, lag one", "", "| Text | A | B | Own lines |", "|---|---:|---:|---:|"]
    out += [f"| {name} | " + " | ".join(f"{v[k]:.3f}" if k in v else "—" for k in "ABX") + " |"
            for name, v in ratios.items()]
    out += ["", "## Control: T658's tables", "", "| Reading | Rows | T658 rows | Rows that differ |", "|---|---:|---:|---:|"]
    out += [f"| {name} | {c['rows']} | {c['saved']} | {c['differ']} |" for name, c in control.items()]
    (ROOT / "scores.md").write_text("\n".join(out) + "\n")
    (ROOT / "tables.md").write_text("# T677 · Full tables\n" + "".join(r.pop("table") for r in results))
    (ROOT / "scores.json").write_text(json.dumps(dict(verdict=verdict, texts=results, same_opening=ratios,
                                                      control=control), indent=1, ensure_ascii=False) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]))
