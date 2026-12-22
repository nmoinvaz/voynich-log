"""T666: T649's scribe (arm c) who also glances at the opener of the line above. Plan: results/t666/plan.md.
Usage: PYTHONHASHSEED=0 python -P -s -B t666_glance.py REPO BIBLES WORK DL OUTDIR SLOTDL A|B W SEED [plant]"""
import json, os, random, subprocess, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t649_openers as O  # noqa: E402
from t649_openers import N, S, T448  # noqa: E402

LEAN = {"y": ("o", "d"), "o": ("q",), "d": ("q",), "s": ("q",), "q": ("ch", "sh")}
PAIRS = {(a, b) for a, bs in LEAN.items() for b in bs}
LOWERS = ("o", "d", "q", "ch", "sh")
WEIGHTS, T649C = (0, .5, 1, 2), "agent/t649-opener-choice:results/t649/c"


def tag(w, plant=False): return ("plant_" if plant else "") + "w" + f"{w:g}".replace(".", "")


class Glanced(random.Random):
    """T649's respelling stream, with each spelling that pairs with the opener above weighted 1+w."""

    def choices(self, population, weights=None, *, cum_weights=None, k=1):
        lean = LEAN.get(self.hand.above, ())
        return super().choices(population, [c * (1 + self.hand.w * (o[2][0] in lean)) for o, c in zip(population, weights)], k=k)


def state(sc): return sc.rnd.getstate(), sc.coin.getstate(), sc.alter.getstate(), list(sc.deck), sc.hist.copy()


def restore(sc, keep):
    sc.rnd.setstate(keep[0]); sc.coin.setstate(keep[1]); sc.alter.setstate(keep[2]); sc.deck = list(keep[3]); sc.hist = keep[4].copy()


class Glance(O.Hand):
    """T649's hand under arm c, glancing at the first glyph of the line just closed."""

    def __init__(self, L, w, plant=False):
        super().__init__("c", L)
        self.w, self.plant = w, plant

    def start(self, seed):
        super().start(seed)
        self.above, self.aboves, self.look = None, [], random.Random(f"glance {seed}")
        if self.w:
            self.rng = Glanced(f"open {seed}"); self.rng.hand = self

    def close(self, lines, cur):
        self.above = cur[0][0] if cur else None
        super().close(lines, cur)

    def spellings(self, unit, default):
        out = super().spellings(unit, default)
        if not self.plant: return out
        mean = sum(c for c, _, _ in out) / len(out) if out else 1
        return out + [(mean, g + "".join(default[1:]), (g, *default[1:])) for g in LOWERS]

    def keep(self):
        return self.look.random() < 1 / (1 + self.w)

    def open(self, sc, u):
        self.aboves.append(self.above)
        lean = LEAN.get(self.above, ())
        if not self.w or not lean: return super().open(sc, u)
        before = state(sc)
        x = N.glyphs(sc.word(u, None)); restore(sc, before)
        again = N.glyphs(sc.word(u, None)); restore(sc, before)
        self.log["first thought differs"] += again != x
        opts = self.spellings(u, x)
        if x[0] not in lean and any(o[2][0] in lean for o in opts):
            self.log["glance weighed"] += 1
            if not self.keep():
                while True:
                    o = self.look.choices(opts, [c for c, _, _ in opts])[0]
                    if o[2][0] in lean or self.keep(): break
                sc.forced, x = o[1], None
                self.log["set aside"] += 1
        respelled = self.log["respelled"]
        out = super().open(sc, u)
        self.log["first thought differs"] += x is not None and self.log["respelled"] == respelled and out != x
        self.log["paired"] += out[0] in lean
        return out


def paragraphs(T): return [[ln[0][0] for ln in para] for pg in T for para in pg]


def pair_count(T): return sum((a, b) in PAIRS for p in paragraphs(T) for a, b in zip(p, p[1:]))


def t649_file(name): return subprocess.run(["git", "-C", str(HERE), "show", f"{T649C}/{name}"], check=True, capture_output=True, text=True).stdout


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out, L, w, seed = Path(sys.argv[5]).resolve(), sys.argv[7], float(sys.argv[8]), int(sys.argv[9])
    plant = sys.argv[10:] == ["plant"]
    assert w in WEIGHTS and sys.argv[10:] in ([], ["plant"])
    name = tag(w, plant)
    for d in (name, "runs"): (out / d).mkdir(parents=True, exist_ok=True)
    record = out / "runs" / f"{L}_{name}_seed{seed}.json"
    if w and not plant and not json.loads((out / "controls.json").read_text())["pass"]: sys.exit("control-failed")
    t0 = time.time()
    hand = Glance(L, w, plant)
    make, V, dump, layout = O.desk(L, out, hand)
    try: T, recovered, extra = make(L, seed)
    except (RuntimeError, ValueError) as e:
        record.write_text(json.dumps({"undecodable": str(e)}, indent=1) + "\n"); sys.exit(f"{L} {name} {seed} {e}")
    lines = O.later(T)
    every = [ln for pg in T for para in pg for ln in para]
    now = O.counts(lines)
    x = {"w": w, "plant": plant, "later": now, "all": O.counts(every), "lines": len(every), "later_lines": len(lines),
         "words": sum(map(len, every)), "tally_agrees": all(now[g] == (hand.opens[g], hand.total[g]) for g in O.GLYPHS),
         "starts_seen": len(hand.menus), "log": dict(hand.log), "menus": hand.menus, "recovered": recovered, **extra,
         "sees_above": hand.aboves == [a for p in paragraphs(T) for a in p[:-1]], "pairs": pair_count(T)}
    x["reads_back"] = S.sound(x) and not hand.log["opener misread"]
    stem = out / name / f"{L}_seed{seed}"
    Path(f"{stem}.lines.jsonl").write_text(dump(T)); Path(f"{stem}.layout.json").write_text(layout(T))
    if w == 0 and not plant:
        x["identical"] = [dump(T) == t649_file(f"{L}_seed{seed}.lines.jsonl"), layout(T) == t649_file(f"{L}_seed{seed}.layout.json")]
    if not plant:
        x |= V.measure(T, L)
        x["misses"] = T448.misses(x["t448"], json.loads((S.RES / f"t595/runs_{L}.json").read_text())["voynich"]["t448"])
    x["seconds"] = round(time.time() - t0)
    record.write_text(json.dumps(x) + "\n")
    print(L, name, seed, {g: f"{O.share(c):.1%}" for g, c in now.items()}, "pairs", x["pairs"], x.get("identical"), x.get("misses"),
          round(recovered, 4), x["reads_back"], x["tally_agrees"], x["sees_above"], x["starts_seen"] == x["later_lines"], x["log"],
          f"{x['seconds']}s", flush=True)
