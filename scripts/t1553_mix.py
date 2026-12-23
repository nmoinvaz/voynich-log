"""T1553: recount of T285, fallback words from the previous page with probability v, else the master list.
Usage: t1553_mix.py RESEARCH OUT.json [time | hash]"""
import inspect, json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
argv, sys.argv = sys.argv, [sys.argv[0]] + ["."] * 4  # the shared loaders read argv when imported
import mx  # noqa: E402
from t280_s79_pages import row  # noqa: E402
sys.argv = argv

GRID = (.3, .5, .7, .8, .9, .95)
SEEDS = range(11, 19)
TEST = (12, 13, 14)
LINE = "if src is None: src = r.choices(mots_r, poids)[0]"

repo = Path(sys.argv[1]).resolve()
mx.setup(str(repo), str(Path.home() / "Source/voynich-log/dl"))
fab = repo / "research/2026-12-19-fabrication"
sys.path.insert(0, str(fab))
import batterie as B, fabriquer as F1, fabriquer2 as F2  # noqa: E402,E401

def scribe(repli):
    src = inspect.getsource(F1.fabriquer)
    assert src.count(LINE) == 1
    ns = dict(vars(F1), repli=repli)
    exec(compile(src.replace(LINE, "if src is None: src = repli(r, pages, mots_r, poids)"), "fabriquer", "exec"), ns)
    return ns["fabriquer"]

def mix(v):
    def repli(r, pages, mots_r, poids):
        if pages and r.random() < v:
            return r.choice([w for l in pages[-1] for w in l])
        return r.choices(mots_r, poids)[0]
    return scribe(repli)

def misses(pages, known):
    m = B.mesurer(pages)
    words = [w for p in pages for l in p for w in l]
    m["mots_existants"] = round(sum(w in known for w in words) / len(words), 4)
    m["formes_existantes"] = round(sum(w in known for w in set(words)) / len(set(words)), 4)
    return F2.note(m, json.loads((fab / "INTERVALLES2.json").read_text())["B"])[0]

def keep(r):
    return dict(style=r["style"], share=r["share"], rise=r["rise"], gm=r["gm"], cv={str(s): x for s, x in r["cv"].items()})

assert F1.retoucher.__module__ == "fabriquer" and "fabriquer3" not in sys.modules
R = json.loads((fab / "REGLAGES3.json").read_text())
mep, res, known = F2.section("B", R["reserve"])
plain = scribe(lambda r, pages, mots_r, poids: r.choices(mots_r, poids)[0])
assert plain(mep, res, R, 11) == F1.fabriquer(mep, res, R, 11)

V = B.voynich("ZL", "B")
sh = list(V)
__import__("random").Random(3).shuffle(sh)
out = dict(voynich=keep(row("Voynich B", V)), shuffled=keep(row("Voynich B, page order shuffled", sh)), runs={})

def one(v, seed):
    t = time.time()
    pages = mix(v)(mep, res, R, seed)
    out["runs"][f"{v} {seed}"] = keep(row(f"v {v}, seed {seed}", pages))
    if v == .9 and seed in TEST:
        out["runs"][f"{v} {seed}"]["misses"] = misses(pages, known)
    print(f"v {v} seed {seed}: {time.time() - t:.0f} s", file=sys.stderr, flush=True)

if sys.argv[3:] == ["time"]:
    one(.9, 12)
    sys.exit()

if sys.argv[3:] == ["hash"]:  # batterie.sens draws in set order, so run this without -I and set PYTHONHASHSEED
    for seed in TEST:
        one(.9, seed)
        r = out["runs"][f"0.9 {seed}"]
        sens = B.mesurer(mix(.9)(mep, res, R, seed))["sens_ordre_des_mots_ecart"]
        print(f"seed {seed}: sens {sens}, misses {len(r['misses'])}", flush=True)
    sys.exit()

for v in GRID:
    one(v, 11)
target = out["voynich"]["style"]
best = out["v_star"] = min(GRID, key=lambda v: abs(out["runs"][f"{v} 11"]["style"] - target))
for v in GRID:
    for seed in SEEDS[1:]:
        one(v, seed)
if best != .9:
    for seed in TEST:
        out["runs"][f"{best} {seed}"]["misses"] = misses(mix(best)(mep, res, R, seed), known)
Path(sys.argv[2]).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
