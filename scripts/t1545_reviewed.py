"""T1545: the rebuild of t1545_scribe.py with each step T288 leaves unstated set to the reviewed code's convention.
Usage: t1545_reviewed.py REPO OUT.json"""
import json, math, os, random, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

REPO = Path(sys.argv[1]).resolve(); OUT = Path(sys.argv[2])
sys.argv = [sys.argv[0], str(REPO), str(Path.home() / "Source/voynich-log/dl/bible"), str(OUT), str(Path.home() / "Source/voynich-log/dl")]  # shared imports read these
import mx  # noqa: E402
FAB = REPO / "research/2026-12-19-fabrication"
mx.setup(str(REPO), str(Path.home() / "Source/voynich-log/dl"))
sys.path.insert(0, str(FAB))
import fabriquer as F1, fabriquer2 as F2  # noqa: E402,E401
from t280_s79_pages import row  # noqa: E402

B = F2.B
L, V_PREV = 60, 0.8
SEARCH_MIX, TEST_MIX = 8, 8


def back_reviewed(r, size):
    return max(0, size - 1 - int(r.expovariate(1 / L)))


def back_blind(r, size):
    return max(0, size - (1 + int(math.log(1 - r.random()) / math.log(1 - 1 / L))))


def swap(w, r, H):
    for _ in range(8):
        a, b = r.choice(F1.RETOUCHES); s = "^" + w + "$"
        pos = [i for i in range(len(s)) if s.startswith(a, i)]
        if not pos:
            continue
        i = r.choice(pos); n = (s[:i] + b + s[i + len(a):]).replace("^", "").replace("$", "")
        if 1 <= len(n) <= 12 and n != w and F2.permis(n, H):
            return n
    return w


def scribe(layout, master, R, seed, back):
    r = random.Random(seed); words = [w for w, _ in master]; weights = [n for _, n in master]
    H = F2.habitudes(master); pages = []; prev = []
    for lengths in layout:
        page = []; done = []; run = None
        for n in lengths:
            line = []
            while len(line) < n:
                j = len(line); u = r.random(); src = None; variant = False
                if run is not None and run + 1 < len(done) - 1 and r.random() < R["suite"]:
                    run += 1; src = done[run]
                elif page and u < R["haut"]:
                    h = page[-1]; src = h[min(len(h) - 1, max(0, j + r.choice((-1, 0, 0, 1))))]
                elif line and u < R["haut"] + R["gauche"]:
                    src = line[-r.choice((1, 1, 2, 3)) if len(line) >= 3 else -1]; variant = True
                elif done and u < R["haut"] + R["gauche"] + R["page"]:
                    run = back(r, len(done)); src = done[run]
                if src is None:
                    src = r.choice(prev) if prev and r.random() < V_PREV else r.choices(words, weights)[0]
                w = src
                if variant or r.random() > R["tel_quel"]:
                    w = swap(w, r, H)
                    if r.random() < R["deux_retouches"]:
                        w = swap(w, r, H)
                if line and r.random() < R["accord"]:
                    p = line[-1]
                    if p.endswith("y") and w.startswith("o"):
                        w = "q" + w
                    elif p[-1] in "rlns" and w.startswith("qo"):
                        w = w[1:]
                    elif p[-1] in "rl" and w.startswith("d") and len(w) > 2:
                        w = w[1:]
                if j == 0 and r.random() < R["marque_debut"]:
                    w = r.choice(F1.INITIALES) + (w[1:] if r.random() < 0.5 and len(w) > 2 else w)
                if j == n - 1 and n > 1 and r.random() < R["marque_fin"]:
                    for a, b in r.sample(F1.FINALES, len(F1.FINALES)):
                        if w.endswith(a) and len(w) > len(a):
                            w = w[:len(w) - len(a)] + b
                            break
                if j < n - 1 and len(w) >= 4 and r.random() < R["coupure"]:
                    for g in r.sample(F1.COUPES, len(F1.COUPES)):
                        k = w.rfind(g)
                        if k >= 2 and k + len(g) == len(w):
                            line.append(w[:k]); done.append(w[:k]); w = g
                            break
                line.append(w); done.append(w)
            page.append(line)
        pages.append(page); prev = done
    return pages


INT = json.load(open(FAB / "INTERVALLES2.json"))["B"]
VOY = row("Voynich B", B.voynich("ZL", "B"))


def evaluate(name, R, seed, mix, back=back_reviewed):
    layout, master, known = F2.section("B", R["reserve"])
    pages = scribe(layout, master, R, seed, back)
    B.N_MEL = mix
    m = B.mesurer(pages)
    fab = [w for pg in pages for l in pg for w in l]
    m["mots_existants"] = round(sum(w in known for w in fab) / len(fab), 4)
    m["formes_existantes"] = round(sum(w in known for w in set(fab)) / len(set(fab)), 4)
    missed, dist = F2.note(m, INT)
    d = row(name, pages)
    drift = []
    if abs(d["style"] - VOY["style"]) > 0.25 * VOY["style"]:
        drift.append("page style")
    if abs(d["rise"] - VOY["rise"]) > 0.10:
        drift.append("rise")
    if any(abs(d["cv"][s] - VOY["cv"][s]) > 0.10 for s in (24, 384, 6144)):
        drift.append("curve")
    far = abs(d["style"] - VOY["style"]) / VOY["style"] + abs(d["rise"] - VOY["rise"]) + sum(abs(d["cv"][s] - VOY["cv"][s]) for s in (24, 384, 6144))
    print(f"<!-- {name}: S79 misses {len(missed)} {missed}, drift misses {drift} -->", flush=True)
    return dict(name=name, seed=seed, missed=missed, distance=dist + far, drift=drift, measures=m, **d)


base = json.load(open(FAB / "REGLAGES.json"))
rng = random.Random(20261222); trials = []; best = None
for t in range(40):
    R = dict(base) if t == 0 else F2.varier(best[2], rng)
    e = evaluate(f"trial {t}", R, 1, SEARCH_MIX); e["settings"] = R; trials.append(e)
    key = (len(e["missed"]) + len(e["drift"]), e["distance"])
    if best is None or key < best[0]:
        best = (key, t, R)
tests = [evaluate(f"test seed {s}", best[2], s, TEST_MIX) for s in (21, 22, 23)]
other = {"blind geometric draw": [evaluate(f"draw, seed {s}", best[2], s, TEST_MIX, back_blind) for s in (21, 22, 23)],
         "N_MEL 30": [evaluate(f"N_MEL 30, seed {s}", best[2], s, 30) for s in (21, 22, 23)]}
OUT.write_text(json.dumps(dict(hashseed=os.environ.get("PYTHONHASHSEED"), voynich=VOY, trials=trials,
                               best_trial=best[1], best_settings=best[2], tests=tests, other=other), indent=1, sort_keys=True) + "\n")
print("best trial", best[1], best[0], json.dumps(best[2]))
