"""T820: T666's and T683's scribes with planted copies of T658's seven opening pairs. Plan: results/t820/plan.md.
Usage: PYTHONHASHSEED=0 python -P -s -B t820_plant.py REPO BIBLES WORK DL OUTDIR SLOTDL g1|g2|g3 A|B SEED RATE_PCT PLANT_SEED E [bare]
g1 = T666 w 0, g2 = T666 w 2, g3 = T683 before w 2 v 2. E is the eligible share of later lines (0 < E <= 1); bare runs the generator unwrapped."""
import json, os, random, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t649_openers as O  # noqa: E402
import t649_report as R  # noqa: E402
import t666_glance as G  # noqa: E402
import t666_report as R666  # noqa: E402
import t683_glance as M  # noqa: E402
from t649_openers import S  # noqa: E402
from t666_glance import LEAN  # noqa: E402

GENS = {"g1": ("t666", 0), "g2": ("t666", 2), "g3": ("t683", 2)}


class Planter:
    """Wraps only open: the generator's open runs first, then a copied pair may replace the opener's first glyph."""

    def set_plant(self, rate, e, seed):
        self.p_eff, self.pseed = min(1.0, rate / e) if rate else 0.0, seed
        self.count = {"later": 0, "eligible": 0, "planted": 0, "changed": 0}

    def start(self, seed):
        super().start(seed)
        self.pl = random.Random(self.pseed)

    def open(self, sc, u):
        x = super().open(sc, u)
        above, c = self.above, self.count
        c["later"] += 1
        if above not in LEAN: return x
        c["eligible"] += 1
        r, g = self.pl.random(), self.pl.choice(LEAN[above])
        if r < self.p_eff:
            c["planted"] += 1; c["changed"] += x[0] != g
            x = type(x)((g, *x[1:]))
        return x


class P666(Planter, G.Glance): pass
class P683(Planter, M.Glance): pass


def hand(gen, L, plant):
    which, w = GENS[gen]
    if which == "t666": return (P666 if plant else G.Glance)(L, w)
    return (P683 if plant else M.Glance)(L, "before", w, 2)


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out, gen, L, seed, rate = Path(sys.argv[5]).resolve(), sys.argv[7], sys.argv[8], int(sys.argv[9]), float(sys.argv[10]) / 100
    pseed, e, bare = int(sys.argv[11]), float(sys.argv[12]), sys.argv[13:] == ["bare"]
    assert gen in GENS and sys.argv[13:] in ([], ["bare"]) and 0 < e <= 1 and not (bare and rate)
    name = f"{gen}_p{rate * 100:g}" + ("_bare" if bare else "")
    for d in (name, "runs"): (out / d).mkdir(parents=True, exist_ok=True)
    record = out / "runs" / f"{L}_{name}_seed{seed}.json"
    t0 = time.time()
    h = hand(gen, L, not bare)
    if not bare: h.set_plant(rate, e, pseed)
    make, V, dump, layout = O.desk(L, out, h)
    try: T, recovered, extra = make(L, seed)
    except (RuntimeError, ValueError) as err:
        record.write_text(json.dumps({"undecodable": str(err)}, indent=1) + "\n"); sys.exit(f"{L} {name} {seed} {err}")
    lines = O.later(T)
    every = [ln for pg in T for para in pg for ln in para]
    now = O.counts(lines)
    x = {"gen": gen, "rate": rate, "bare": bare, "plant_seed": pseed, "e": e, "later": now, "all": O.counts(every), "lines": len(every),
         "later_lines": len(lines), "words": sum(map(len, every)), "tally_agrees": all(now[g] == (h.opens[g], h.total[g]) for g in O.GLYPHS),
         "starts_seen": len(h.menus), "log": dict(h.log), "recovered": recovered, **extra, "sees_above": h.aboves == [a for p in G.paragraphs(T) for a in p[:-1]],
         "pairs": G.pair_count(T), "same": M.same_count(T), "plant": getattr(h, "count", None), "seven": R666.seven(T)}
    x["reads_back"] = S.sound(x) and not h.log["opener misread"]
    stem = out / name / f"{L}_seed{seed}"
    Path(f"{stem}.lines.jsonl").write_text(dump(T)); Path(f"{stem}.layout.json").write_text(layout(T))
    R.beside(out, Path(sys.argv[1]).resolve(), L, name, seed)
    x["seconds"] = round(time.time() - t0)
    record.write_text(json.dumps(x) + "\n")
    print(L, name, seed, "pairs", x["pairs"], "plant", x["plant"], f"{x['seconds']}s", flush=True)
