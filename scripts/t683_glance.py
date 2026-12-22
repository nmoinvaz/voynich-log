"""T683: T666's glancing scribe who also avoids repeating the opener above, with the glance before or after his tally.
Plan: results/t683/plan.md.
Usage: PYTHONHASHSEED=0 python -P -s -B t683_glance.py REPO BIBLES WORK DL OUTDIR SLOTDL A|B before|after W V SEED [plant]"""
import json, os, random, subprocess, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t649_openers as O  # noqa: E402
import t666_glance as G  # noqa: E402
from t649_openers import N, S, T448, kind  # noqa: E402
from t666_glance import LEAN, state, restore  # noqa: E402

ORDERS, WS, VS = ("before", "after"), (0, 2), (0, 1, 2)
PLANTED = ("y", "t", "s", *G.LOWERS)
T666 = "origin/agent/t666-opener-glance:results/t666"


def tag(order, w, v, plant=False): return ("plant_" if plant else "") + f"{order}_w{w:g}_v{v:g}"


def same_count(T): return sum(a == b for p in G.paragraphs(T) for a, b in zip(p, p[1:]))


class Weighed(random.Random):
    """T649's respelling stream with each option's card weight times the hand's weight for it."""

    def choices(self, population, weights=None, *, cum_weights=None, k=1):
        return super().choices(population, [c * self.hand.weight(o[2][0]) for o, c in zip(population, weights)], k=k)


class Glance(G.Glance):
    def __init__(self, L, order, w, v, plant=False):
        super().__init__(L, w, plant)
        self.order, self.v = order, v

    def weight(self, first):
        """Glance weight 1+w for a first glyph that pairs with the opener above, 1/(1+v) for one that repeats it."""
        return (1 + self.w if first in LEAN.get(self.above, ()) else 1) / (1 + self.v if first == self.above else 1)

    def start(self, seed):
        G.Glance.start(self, seed)
        self.rng = random.Random(f"open {seed}")
        if self.order == "before" and (self.w or self.v):
            self.rng = Weighed(f"open {seed}"); self.rng.hand = self

    def spellings(self, unit, default):
        out = O.Hand.spellings(self, unit, default)
        if not self.plant: return out
        mean = sum(c for c, _, _ in out) / len(out) if out else 1
        return out + [(mean, g + "".join(default[1:]), (g, *default[1:])) for g in PLANTED]

    def choose(self, opts, x, first):
        """He keeps x with probability weight(x) over the best weight among opts, else draws again from opts by card
        weight and keeps a draw with the same chance. Returns the spelling set aside for, or None."""
        top = max(self.weight(o[2][0]) for o in opts)
        keep = self.weight(first) / top
        if keep >= 1: return None
        self.log["glance weighed"] += 1
        if self.look.random() < keep: return None
        while True:
            o = self.look.choices(opts, [c for c, _, _ in opts])[0]
            a = self.weight(o[2][0]) / top
            if a >= 1 or self.look.random() < a: break
        self.log["set aside"] += 1
        return o

    def open(self, sc, u):
        if self.order == "after": return self.after(sc, u)
        self.aboves.append(self.above)
        if not self.v and (not self.w or not LEAN.get(self.above, ())): return O.Hand.open(self, sc, u)
        before = state(sc)
        x = N.glyphs(sc.word(u, None)); restore(sc, before)
        again = N.glyphs(sc.word(u, None)); restore(sc, before)
        self.log["first thought differs"] += again != x
        o = self.choose(self.spellings(u, x), x, x[0])
        if o: sc.forced, x = o[1], None
        respelled = self.log["respelled"]
        out = O.Hand.open(self, sc, u)
        self.log["first thought differs"] += x is not None and self.log["respelled"] == respelled and out != x
        self.log["paired"] += out[0] in LEAN.get(self.above, ())
        self.log["repeated"] += out[0] == self.above
        return out

    def after(self, sc, u):
        """T649's open under arm c, then the glance picks among the spellings the tally leaves."""
        self.aboves.append(self.above)
        x = N.glyphs(sc.word(u, None))
        self.menus.append((len({o[0] for _, _, o in O.options(u, None)}), *(any(o[0] == g for _, _, o in O.options(u, None)) for g in O.GLYPHS[:2]),
                           any(o[0] != "ch" for _, _, o in O.options(u, None)), "y" in self.seen | self.firsts(u, x), "t" in self.seen | self.firsts(u, x)))
        self.seen = set()
        far = {g: self.distance(g) for g in self.firsts(u, x)}
        best = min(far.values())
        left = [o for o in self.spellings(u, x) if far[kind(o[2])] == best]
        if far[kind(x)] > best:
            sc.forced = self.rng.choices(left, [o[0] for o in left])[0][1]
            x = N.glyphs(sc.word(u, None)); self.log["respelled"] += 1
        if left and (self.w or self.v):
            o = self.choose(left, x, x[0])
            if o: sc.forced = o[1]; x = N.glyphs(sc.word(u, None))
        read = O.U.parse("".join(x)) or next(iter(O.U.restorations(x)), None)
        self.log["opener misread"] += read != u
        self.log["paired"] += x[0] in LEAN.get(self.above, ())
        self.log["repeated"] += x[0] == self.above
        return x


def reference(name):
    return subprocess.run(["git", "-C", str(HERE), "show", f"{T666}/{name}"], check=True, capture_output=True, text=True).stdout


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out, L, order, w, v, seed = Path(sys.argv[5]).resolve(), sys.argv[7], sys.argv[8], float(sys.argv[9]), float(sys.argv[10]), int(sys.argv[11])
    plant = sys.argv[12:] == ["plant"]
    assert order in ORDERS and w in WS and v in VS and sys.argv[12:] in ([], ["plant"])
    name = tag(order, w, v, plant)
    for d in (name, "runs"): (out / d).mkdir(parents=True, exist_ok=True)
    record = out / "runs" / f"{L}_{name}_seed{seed}.json"
    if (w or v) and not plant and not json.loads((out / "controls.json").read_text())["pass"]: sys.exit("control-failed")
    t0 = time.time()
    hand = Glance(L, order, w, v, plant)
    make, V, dump, layout = O.desk(L, out, hand)
    try: T, recovered, extra = make(L, seed)
    except (RuntimeError, ValueError) as e:
        record.write_text(json.dumps({"undecodable": str(e)}, indent=1) + "\n"); sys.exit(f"{L} {name} {seed} {e}")
    lines = O.later(T)
    every = [ln for pg in T for para in pg for ln in para]
    now = O.counts(lines)
    x = {"order": order, "w": w, "v": v, "plant": plant, "later": now, "all": O.counts(every), "lines": len(every), "later_lines": len(lines),
         "words": sum(map(len, every)), "tally_agrees": all(now[g] == (hand.opens[g], hand.total[g]) for g in O.GLYPHS),
         "starts_seen": len(hand.menus), "log": dict(hand.log), "menus": hand.menus, "recovered": recovered, **extra,
         "sees_above": hand.aboves == [a for p in G.paragraphs(T) for a in p[:-1]], "pairs": G.pair_count(T), "same": same_count(T)}
    x["reads_back"] = S.sound(x) and not hand.log["opener misread"]
    stem = out / name / f"{L}_seed{seed}"
    Path(f"{stem}.lines.jsonl").write_text(dump(T)); Path(f"{stem}.layout.json").write_text(layout(T))
    if not plant and v == 0 and (w == 0 or (w == 2 and order == "before")):
        d = f"w{w:g}"
        x["identical"] = [dump(T) == reference(f"{d}/{L}_seed{seed}.lines.jsonl"), layout(T) == reference(f"{d}/{L}_seed{seed}.layout.json")]
    if not plant:
        x |= V.measure(T, L)
        x["misses"] = T448.misses(x["t448"], json.loads((S.RES / f"t595/runs_{L}.json").read_text())["voynich"]["t448"])
    x["seconds"] = round(time.time() - t0)
    record.write_text(json.dumps(x) + "\n")
    print(L, name, seed, {g: f"{O.share(c):.1%}" for g, c in now.items()}, "pairs", x["pairs"], "same", x["same"], x.get("identical"), x.get("misses"),
          round(recovered, 4), x["reads_back"], x["tally_agrees"], x["sees_above"], x["starts_seen"] == x["later_lines"], x["log"],
          f"{x['seconds']}s", flush=True)
