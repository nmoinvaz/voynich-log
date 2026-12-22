"""T686: Timm's generator in its own lines through T677's gate and score. See results/t686/plan.md.
Usage: t686_run.py REPO BIBLES WORK DL gate|score"""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import hashlib
import json
import statistics
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t389_panel as panel
import t458_selfcite as port
import t586_openings as mi
import t658_pairs as t658
import t658_screen as screen
import t677_gate as gating
import t677_score as scoring
from t677_prep import encode

LOG = Path(__file__).resolve().parents[1]
ROOT, T677, T586 = LOG / "results/t686", LOG / "results/t677", LOG / "results/t586"
gating.ROOT = ROOT  # its temporary GC rendering goes here
SEEDS, LINES, PAGE = (19, 1, 2, 3), 1200, 29
MAIN, OWN, FIRST = "Timm 4,800 lines", "Timm 4,800 lines, own paragraphs", "First 1,200 lines"


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class Marked(port.Generator):
    """The port, noting which lines it starts a paragraph on."""
    def line(self, para_initial, para_final):
        self.starts.append(para_initial)
        return super().line(para_initial, para_final)


def generate(dl):
    runs, starts = [], []
    for seed in SEEDS:
        runs.append(port.generate(dl, seed, LINES))
        marked = Marked(seed, LINES)
        marked.starts = [True]
        if marked.run() != runs[-1]:
            raise ValueError("noting paragraph starts changed the text")
        starts.append(marked.starts)
    return runs, starts


def shape(lines):
    words = [w for line in lines for w in line.split()]
    return dict(lines=len(lines), words=len(words), types=len(set(words)),
                word_length=statistics.mean(map(len, words)), line_length=statistics.mean(map(len, lines)))


def port_check(repo, first):
    raw = (repo / "voynich_phase6/data/timm_generated_text.txt").read_bytes()
    stored = [line for line in raw.split(b"\n") if line and not line.startswith(b"#")]
    ours, theirs = shape(first), shape([line.decode() for line in stored])
    exact = b"\n".join(stored) == "\n".join(first).encode()
    close = all(abs(ours[k] / theirs[k] - 1) <= .02 for k in ("word_length", "types", "line_length"))
    return dict(byte_for_byte=exact, within_2_percent=close, generated=ours, stored=theirs,
                stored_file_sha256=hashlib.sha256(raw).hexdigest())


def pages(run, starts=None):
    """One run as T389's pages: a list of paragraphs, each a list of lines of glyph words."""
    lines = [[tuple(panel.vx.glyphs(w)) for w in line.split()] for line in run]
    if starts is None:
        return panel.chunk(lines, PAGE)
    out = []
    for i, line in enumerate(lines):
        if i % PAGE == 0:
            out.append([])
        if i % PAGE == 0 or starts[i]:
            out[-1].append([])
        out[-1][-1].append(line)
    return out


def coded(name, book):
    blocks = panel.L_to_P(panel.as_L(book))
    top, paras, share = encode([[line[0][0] for line in b["lines"]] for b in blocks])
    return dict(name=name, stage=2, classes=top, covered=share, paras=paras, blind=gating.blinded(paras))


def texts(dl):
    runs, starts = generate(dl)
    out = {MAIN: coded(MAIN, [p for run in runs for p in pages(run)]),
           OWN: coded(OWN, [p for run, s in zip(runs, starts) for p in pages(run, s)]),
           FIRST: coded(FIRST, pages(runs[0]))}
    return runs, out


def hashes(runs, made):
    return dict(runs={str(s): sha("\n".join(r) + "\n") for s, r in zip(SEEDS, runs)},
                coded={n: sha(json.dumps([t["classes"], t["paras"]])) for n, t in made.items()})


def gate(repo, dl):
    t658.check("")
    runs, made = texts(dl)
    check = dict(port=port_check(repo, runs[0]), sha256=hashes(runs, made))
    saved = next(t for t in json.loads((T677 / "paras.json").read_text()) if t["name"] == scoring.OWN_TIMM)
    check["first_coded_equals_t677"] = all(saved[k] == made[FIRST][k] for k in ("classes", "paras"))
    (ROOT / "check.json").write_text(json.dumps(check, indent=1) + "\n")
    print(json.dumps(check, indent=1), flush=True)
    if not (check["port"]["byte_for_byte"] or check["port"]["within_2_percent"]):
        raise SystemExit("port check failed")

    zl = next(t for t in gating.voynich(repo, dl) if t["name"] == gating.CONTROL)
    jobs = [made[MAIN], made[OWN], made[FIRST], zl]
    with ProcessPoolExecutor(len(jobs)) as pool:
        results = list(pool.map(gating.gate, jobs))
    (ROOT / "gate.json").write_text(json.dumps(results, indent=1, ensure_ascii=False) + "\n")
    (ROOT / "gate.md").write_text(gating.listing(results).replace("# T677", "# T686"))
    print((ROOT / "gate.md").read_text())

    old = next(r for r in json.loads((T677 / "gate.json").read_text()) if r["name"] == scoring.OWN_TIMM)
    new = json.loads(json.dumps(results[2]))
    print("first 1,200 lines gate equals T677's:", {**new, "name": old["name"]} == old)
    print("ZL powered:", results[3]["powered"])


def opening_mi(d):
    null = d.stack("F", mi.NULL, mi.SEED)
    s = mi.summarize(d.counts(*d.pairs(d.order()), "F")["all"], null["all"])
    return dict(pairs=s["N"], mi=s["mi"], z=s["mi_z"])


def lines_mi(paras):
    """T586's lines object over paragraphs already built."""
    build, mi.T.build = mi.T.build, lambda rows, lang, hdr: rows
    try:
        return opening_mi(mi.D("X", paras, None))
    finally:
        mi.T.build = build


def beside(runs):
    voynich = panel.voynich()["L"]
    out = {}
    for lang in "AB":
        ratio = scoring.same_opening([(page, words[0][0]) for lg, page, words, *_ in voynich if lg == lang])
        saved = json.loads((T586 / f"t586_{lang}.json").read_text())["F"]["all"]["mi_z"]
        out[f"Voynich {lang}"] = dict(same_opening=ratio, t586_z=saved, **opening_mi(mi.load(lang)))
    for name, chosen in [(MAIN, list(zip(SEEDS, runs)))] + [(f"seed {s}", [(s, r)]) for s, r in zip(SEEDS, runs)]:
        L = panel.as_L([p for _, run in chosen for p in pages(run)])
        ratio = scoring.same_opening([(page, words[0][0]) for _, page, words, *_ in L])
        out[name] = dict(same_opening=ratio, **lines_mi(panel.L_to_P(L)))
    return out


def score(repo, dl):
    committed = subprocess.run(["git", "-C", str(ROOT), "show", "HEAD:results/t686/gate.json"],
                               capture_output=True, text=True, check=True).stdout
    if committed != (ROOT / "gate.json").read_text():
        raise SystemExit("commit gate.json before scoring")
    gate = {r["name"]: r for r in json.loads(committed)}
    runs, made = texts(dl)
    if hashes(runs, made) != json.loads((ROOT / "check.json").read_text())["sha256"]:
        raise SystemExit("text differs from the gated one")

    listed = lambda name: [(p["codes"][0], p["codes"][1]) for p in gate[name]["pairs"]]
    readings = [t for t in gating.voynich(repo, dl) if t["name"] != gating.ALIKE]
    jobs = [(t, listed(gating.CONTROL)) for t in readings]
    jobs += [(made[n], listed(n)) for n in (MAIN, OWN) if gate[n]["passed"]]
    with ProcessPoolExecutor(gating.PROCESSES) as pool:
        results = list(pool.map(scoring.score, *zip(*jobs)))
    control = {r["name"]: scoring.reproduces(r) for r in results[:3]}
    ratios = beside(runs)

    main = next((r for r in results if r["name"] == MAIN), None)
    if not main:
        verdict = f"fails: {gate[MAIN]['powered']} powered pairs, 16 needed"
    elif main["excess"] >= 7:
        verdict = "shared with a copying generator"
    elif main["excess"] < 3:
        verdict = "Voynich-specific against it"
    else:
        verdict = "mixed"

    out = ["# T686 · Scores", "", f"Verdict: {verdict}.", "",
           "| Text | Eligible | Powered | Excess pairs | Shortages kept | Shortages displaced |",
           "|---|---:|---:|---:|---:|---:|"]
    for r in results:
        powered = gate[r["name"]]["powered"] if r["name"] in gate else "—"
        out.append(f"| {r['name']} | {r['eligible']} | {powered} | {r['excess']} | {r['short']} | {r['displaced']} |")
    out += ["", "## Excess pairs", "", "| Text | Above→below (observed / expected) |", "|---|---|"]
    for r in results:
        found = sorted((p for p in r["pairs"] if p["sign"] > 0), key=lambda p: -p["observed"] / p["expected"])
        out.append(f"| {r['name']} | " + (", ".join(
            f"{p['above']}→{p['below']} {p['observed']}/{p['expected']:.1f}" for p in found) or "none") + " |")
    out += ["", "## T658's seven", "", "Observed/expected. `*` passes as an excess. `—` is not eligible.", "",
            "| Text | " + " | ".join(f"{a}→{b}" for a, b in scoring.SEVEN) + " |",
            "|---|" + "---:|" * len(scoring.SEVEN)]
    for r in results:
        named = {(p["above"], p["below"]): p for p in r["pairs"]}
        out.append(f"| {r['name']} | " + " | ".join(
            f"{p['observed'] / p['expected']:.2f}{'*' if p['sign'] > 0 else ''}" if (p := named.get(k)) else "—"
            for k in scoring.SEVEN) + " |")
    out += ["", "## Same-opening O/E and opening MI z", "",
            "| Text | Line pairs | Same-opening O/E | MI (bits) | MI z | T586's z |", "|---|---:|---:|---:|---:|---:|"]
    out += [f"| {n} | {v['pairs']} | {v['same_opening']:.3f} | {v['mi']:.3f} | {v['z']:.2f} | "
            + (f"{v['t586_z']:.2f}" if "t586_z" in v else "—") + " |" for n, v in ratios.items()]
    out += ["", "## Control: T658's tables", "", "| Reading | Rows | T658 rows | Rows that differ |", "|---|---:|---:|---:|"]
    out += [f"| {n} | {c['rows']} | {c['saved']} | {c['differ']} |" for n, c in control.items()]
    (ROOT / "scores.md").write_text("\n".join(out) + "\n")
    (ROOT / "tables.md").write_text("# T686 · Full tables\n" + "".join(r.pop("table") for r in results))
    (ROOT / "scores.json").write_text(json.dumps(dict(verdict=verdict, texts=results, beside=ratios,
                                                      control=control), indent=1, ensure_ascii=False) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    repo, bibles, dl = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4])
    panel.setup(repo, bibles, dl)
    {"gate": gate, "score": score}[sys.argv[5]](repo, dl)
