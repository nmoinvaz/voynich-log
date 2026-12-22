"""T677 power gate: single plants on shuffled openings, no observed count. See results/t677/plan.md.
Usage: t677_gate.py REPO BIBLES WORK DL"""
from concurrent.futures import ProcessPoolExecutor
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t658_pairs as t658
import t658_screen as screen
import t677_prep as prep

ROOT = Path(__file__).resolve().parents[1] / "results/t677"
PROCESSES = 6
NEEDED = 16
CONTROL = "Voynich ZL3b"
ALIKE = "Voynich ZL3b, panel classes"


def blinded(paras):
    return [p[:2] + "".join(sorted(p[2:-1])) + p[-1] if len(p) > 4 else p for p in paras]


def voynich(repo, dl):
    """T658's three readings in its classes, and ZL coded like a panel text."""
    t658.gc.shares.old.vx.setup(repo, dl)
    folder = repo / "voynich_20261028/data"
    classes = [screen.NAME[c] for c in prep.CODES]
    with TemporaryDirectory(dir=ROOT) as tmp:
        rendered = Path(tmp) / "GC-eva.txt"
        t658.gc.iv.render(dl / "ivtff/GC2a-n.txt", t658.gc.mapping.tables()["GC"], rendered)
        out = [dict(name=f"Voynich {name}", stage=0, classes=classes, paras=screen.load(path, False),
                    blind=screen.load(path))
               for name, path in (("ZL3b", folder / "ZL3b-n.txt"), ("GC2a", rendered),
                                  ("IT2a", folder / "IT2a-n.txt"))]
    top, paras, _ = prep.encode([g for g, _, _ in screen.pos.load(folder / "ZL3b-n.txt")])
    out.append(dict(name=ALIKE, stage=0, classes=top, paras=paras, blind=blinded(paras)))
    return out


def panel():
    return [dict(t, blind=blinded(t["paras"])) for t in json.loads((ROOT / "paras.json").read_text())]


def name_classes(text):
    """Point T658's labels at this text's symbols."""
    t658.NAME = dict(zip(prep.CODES, text["classes"])) | {"X": "other"}


def gate(text):
    name_classes(text)
    paras = text["blind"]
    expected = screen.means(paras)
    pairs = [k for k in screen.PAIRS if expected[k] >= 5]
    ref = t658.profile(paras, pairs, expected)
    with redirect_stdout(StringIO()):
        recovery = t658.power(paras, ref, expected)
    rng = Random(677)
    calls = []
    for _ in range(20):
        hits, _ = t658.tests(t658.count(t658.study.shuffled(paras, rng)), ref)
        calls.append(len(hits))
    powered = sum(n >= NEEDED for n in recovery.values())
    return dict(name=text["name"], stage=text["stage"], classes=text["classes"], paragraphs=len(paras),
                lines=sum(map(len, paras)), powered=powered, passed=powered >= NEEDED, clean_calls=calls,
                pairs=[dict(above=t658.NAME[a], below=t658.NAME[b], codes=a + b,
                            expected=float(expected[a, b]), found=recovery[a, b]) for a, b in pairs])


def listing(results):
    out = ["# T677 · Power gate (no observed count)", "",
           "| Text | Stage | Paragraphs | Lines | Eligible pairs | Found 16/20 or more | Gate | Clean shuffles with no call "
           "| Calls in 20 shuffles |", "|---|---:|---:|---:|---:|---:|---|---:|---:|"]
    for r in results:
        out.append(f"| {r['name']} | {r['stage'] or '—'} | {r['paragraphs']} | {r['lines']} | {len(r['pairs'])} "
                   f"| {r['powered']} | {'pass' if r['passed'] else 'set aside'} "
                   f"| {r['clean_calls'].count(0)}/20 | {sum(r['clean_calls'])} |")
    out += ["", "## Classes", "", "| Text | Eleven named opening symbols, commonest first |", "|---|---|"]
    out += [f"| {r['name']} | {' '.join(r['classes'])} |" for r in results]
    return "\n".join(out) + "\n"


def main(repo, dl):
    t658.check("")
    readings = {t["name"]: t for t in voynich(repo, dl)}
    control = readings[CONTROL]
    if not (t658.ROOT / "plan.md").read_text().endswith(screen.listing(screen.means(control["blind"])) + "\n"):
        raise ValueError("ZL eligibility list differs from T658")
    texts = panel() + [control, readings[ALIKE]]
    with ProcessPoolExecutor(PROCESSES) as pool:
        # Longest first, so it does not start last.
        jobs = {t["name"]: pool.submit(gate, t) for t in sorted(texts, key=lambda t: -sum(map(len, t["paras"])))}
        results = [jobs[t["name"]].result() for t in texts]
    (ROOT / "gate.json").write_text(json.dumps(results, indent=1, ensure_ascii=False) + "\n")
    (ROOT / "gate.md").write_text(listing(results))
    print(listing(results))
    found = next(r["powered"] for r in results if r["name"] == CONTROL)
    if found != 51:
        raise SystemExit(f"ZL has {found} powered pairs, T658 has 51")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[4]))
