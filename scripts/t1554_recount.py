"""T1554: recount of T289, the near-the-pen copying scribe who sometimes joins words.
Usage: t1554_recount.py OUT.json [--seeds-only J SEED]"""
import json, math, random, statistics, sys, time
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

HOME = Path.home()
REPO = HOME / "Source/voynich-research"
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "research/2026-12-19-fabrication"))
OUT_ARGS = sys.argv
DL = HOME / "Source/voynich-log/dl"
sys.argv = [OUT_ARGS[0], str(REPO), str(DL / "bible"), "unused", str(DL)]  # read at import by shared modules
import mx  # noqa: E402
import fabriquer as F1  # noqa: E402
import fabriquer2 as F2  # noqa: E402
import t280_s79_pages as T280  # noqa: E402
sys.argv = OUT_ARGS

L, V = 60, 0.8
JS = (0.0, 0.02, 0.04, 0.08)
TEST = (21, 22, 23)
# the "Best settings" printed in results/t287.md
SET = {"haut": 0.013301853025000561, "gauche": 0.058541988311086486, "page": 0.32892691907481036,
       "tel_quel": 0.5366996019084022, "deux_retouches": 0.21820374076429747, "marque_debut": 0.98,
       "marque_fin": 0.3466925582439685, "accord": 0.626016378321292, "suite": 0.3169532607899566,
       "coupure": 0.23628795930373034, "reserve": 147}


def scribe(layout, master, R, seed, J):
    """fabriquer.fabriquer with near-the-pen page copies, previous-page fallback and word joining."""
    r = random.Random(seed); mw = [w for w, _ in master]; mp = [n for _, n in master]; pages = []; prev = []
    for lines in layout:
        page = []; written = []; thread = None
        for n in lines:
            line = []; held = ""
            while len(line) < n:
                j = len(line); u = r.random(); src = None; variant = False
                if thread is not None and thread + 1 < len(written) - 1 and r.random() < R["suite"]:
                    thread += 1; src = written[thread]
                elif page and u < R["haut"]:
                    h = page[-1]; src = h[min(len(h) - 1, max(0, j + r.choice((-1, 0, 0, 1))))]
                elif line and u < R["haut"] + R["gauche"]:
                    src = line[-r.choice((1, 1, 2, 3)) if len(line) >= 3 else -1]; variant = True
                elif written and u < R["haut"] + R["gauche"] + R["page"]:
                    k = 1 + int(math.log(1 - r.random()) / math.log(1 - 1 / L))
                    thread = len(written) - min(k, len(written)); src = written[thread]
                if src is None:
                    src = r.choice(prev) if prev and r.random() < V else r.choices(mw, mp)[0]
                w = src
                if variant or r.random() > R["tel_quel"]:
                    w = F1.retoucher(w, r)
                    if r.random() < R["deux_retouches"]: w = F1.retoucher(w, r)
                if line and r.random() < R["accord"]:
                    p = line[-1]
                    if p.endswith("y") and w.startswith("o"): w = "q" + w
                    elif p[-1] in "rlns" and w.startswith("qo"): w = w[1:]
                    elif p[-1] in "rl" and w.startswith("d") and len(w) > 2: w = w[1:]
                if j == 0 and r.random() < R["marque_debut"]:
                    w = r.choice(F1.INITIALES) + (w[1:] if r.random() < 0.5 and len(w) > 2 else w)
                if j == n - 1 and n > 1 and r.random() < R["marque_fin"]:
                    for a, b in r.sample(F1.FINALES, len(F1.FINALES)):
                        if w.endswith(a) and len(w) > len(a): w = w[:len(w) - len(a)] + b; break
                if j < n - 1 and len(w) >= 4 and r.random() < R["coupure"]:
                    for g in r.sample(F1.COUPES, len(F1.COUPES)):
                        k = w.rfind(g)
                        if k >= 2 and k + len(g) == len(w):
                            first = held + w[:k]; held = ""
                            line.append(first); written.append(first); w = g; break
                if J and not held and len(line) < n - 1 and r.random() < J:
                    held = w; continue
                w = held + w; held = ""
                line.append(w); written.append(w)
            page.append(line)
        pages.append(page); prev = written
    return pages


def splits(words):
    c = Counter(words); once = [w for w, n in c.items() if n == 1]
    return sum(any(c.get(w[:i], 0) >= 5 and c.get(w[i:], 0) >= 5 for i in range(1, len(w))) for w in once) / len(once)


def drift_row(pages):
    with redirect_stdout(StringIO()):
        return T280.row("x", pages)


def drift_misses(d, v):
    out = []
    if abs(d["style"] - v["style"]) > .25 * v["style"]: out.append("page style")
    if abs(d["rise"] - v["rise"]) > .10: out.append("rise")
    if any(abs(d["cv"][s] - v["cv"][s]) > .10 for s in (24, 384, 6144)): out.append("curve")
    return out


def table(d):
    return {"style": d["style"], "share": d["share"], "gm": d["gm"], "cv": {str(s): x for s, x in d["cv"].items()}, "rise": d["rise"]}


def measure(layout, master, vocab, J, seed, vrow, nmel):
    F2.B.N_MEL = nmel
    pages = scribe(layout, master, SET, seed, J)
    m = F2.B.mesurer(pages)
    fab = [w for p in pages for l in p for w in l]
    m["mots_existants"] = round(sum(w in vocab for w in fab) / len(fab), 4)
    m["formes_existantes"] = round(sum(w in vocab for w in set(fab)) / len(set(fab)), 4)
    misses, dist = F2.note(m, INT)
    d = drift_row(pages)
    return {"J": J, "seed": seed, "nmel": nmel, "misses": misses, "dist": dist, "drift_misses": drift_misses(d, vrow),
            "split": splits(fab), "drift": table(d), "measures": m}


INT = json.load(open(REPO / "research/2026-12-19-fabrication/INTERVALLES2.json"))["B"]


def main():
    out = Path(sys.argv[1])
    mx.setup(str(REPO), str(HOME / "Source/voynich-log/dl"))
    voy = F2.B.voynich("ZL", "B")
    layout, master, vocab = F2.section("B", SET["reserve"])
    vrow = drift_row(voy)
    vwords = [w for p in voy for l in p for w in l if w]
    res = {"voynich": {"split": splits(vwords), "drift": table(vrow), "tokens": len(vwords)}, "runs": []}
    jobs = [(J, s) for J in JS for s in (1,) + TEST]
    for J, seed in jobs:
        t = time.time()
        res["runs"].append(measure(layout, master, vocab, J, seed, vrow, 8))
        r = res["runs"][-1]
        print(f"J {J} seed {seed}: misses {len(r['misses'])} drift {r['drift_misses']} split {r['split']:.4f} "
              f"style {r['drift']['style']:.2f} rise {r['drift']['rise']:+.2f}", flush=True)
        print(f"  {time.time() - t:.0f}s", file=sys.stderr, flush=True)
    # sensitivity: the module's own N_MEL of 30
    for J, seed in [(J, 1) for J in JS] + [(0.0, s) for s in TEST]:
        r = measure(layout, master, vocab, J, seed, vrow, 30)
        res.setdefault("nmel30", []).append(r)
        print(f"N_MEL 30, J {J} seed {seed}: misses {len(r['misses'])}", flush=True)
    out.write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
