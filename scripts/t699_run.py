"""T699: T595's B scribe fits the last word to the room left. Plan: results/t699/plan.md.
Usage: PYTHONHASHSEED=0 python -P -s -B t699_run.py REPO BIBLES WORK DL OUTDIR SLOTDL P SEED
OUTDIR takes the texts; the record goes to results/t699/runs."""
import collections, hashlib, importlib.util, inspect, json, os, random, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t595_two_scribes as S  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402

ROOT = S.RES / "t699"
SWAPS = (
    ("x = N.glyphs(sc.word(u, last))\n", "x = HAND.unit(sc, u, last, down)\n"),
    ("if not down and cur and cl + len(x) > w * scale:\n",
     "if not down and cur and cl + len(x) > w * scale: x = HAND.squeeze(sc, u, last, x, w * scale - cl)\n"
     "                if not down and cur and cl + len(x) > w * scale:\n"),
    ("down = not pen.random() < LIFT.chance(part[-1], prefix)\n",
     "HAND.mark(len(Out), len(pg), len(lines), len(cur) - 1); down = not pen.random() < LIFT.chance(part[-1], prefix)\n"))


class Hand:
    """The margin: p is the chance he looks for a narrow spelling when a word would overrun."""

    def __init__(self, p, seed):
        self.p, self.rng = p, random.Random(f"margin {seed}")
        self.narrow, self.log, self.marked = False, collections.Counter(), set()

    def spell(self, sc, u, last, narrow):
        sc.narrow = narrow
        x = N.glyphs(sc.word(u, last))
        sc.narrow = False
        return x

    def unit(self, sc, u, last, down):
        self.narrow = self.narrow and down
        return self.spell(sc, u, last, self.narrow)

    def squeeze(self, sc, u, last, x, room):
        self.log["overruns"] += 1
        if not (self.p and self.rng.random() < self.p): return x
        self.log["looked"] += 1
        keep = sc.rnd.getstate(), sc.coin.getstate(), sc.alter.getstate(), list(sc.deck)
        short = self.spell(sc, u, last, True)
        if len(short) <= room:
            self.narrow = True; self.log["fitted"] += 1
            return short
        sc.rnd.setstate(keep[0]); sc.coin.setstate(keep[1]); sc.alter.setstate(keep[2]); sc.deck = list(keep[3])
        return x

    def mark(self, *where):
        if self.narrow: self.marked.add(where)


def hook():
    """Under the margin he takes the fewest glyphs; his last-glyph change still comes after."""
    base = N.Scribe.__mro__[1]
    inner = base.word

    def word(self, unit, last):
        if not getattr(self, "narrow", False): return inner(self, unit, last)
        rule = None
        if last is not None and self.q and self.rnd.random() < self.q:
            rule = self.table(N.cls(last), "unigram" if len(unit) == 1 else "prefix", unit[0])
        return min(H.allowed(unit, rule), key=lambda c: len(c[1]))[0]

    base.word = word


def patched(fn, swaps, space):
    source = inspect.getsource(fn)
    for old, new in swaps:
        assert source.count(old) == 1, old
        source = source.replace(old, new)
    exec(compile(source, "place with a hand at the margin", "exec"), space)
    return space["place"]


def desk(out, hand):
    global N, H
    make, V, dump, layout = S.desk_b(out)
    import t525_table_nearest as H
    import t580_soft_cap_run_on as R
    N = H.N
    spec = importlib.util.spec_from_file_location("t579_unpatched", HERE / "t579_tables_lift_cap.py")
    fresh = importlib.util.module_from_spec(spec); spec.loader.exec_module(fresh)
    plain = R.compiled

    def compiled(fn, swaps, space):
        if fn is not fresh.place: return plain(fn, swaps, space)
        space["HAND"] = hand
        patched(fn, (*swaps, *SWAPS), space)

    R.compiled, R.E.place = compiled, fresh.place
    R.E.place = R.patched()
    R.compiled = plain
    hook()
    return make, V, dump, layout


def finals(T, marked):
    """Line-final words the habit spelled: [marked, lines] for continuing and for all lines."""
    out = {"continuing": [0, 0], "all": [0, 0]}
    for p, page in enumerate(T):
        for q, para in enumerate(page):
            for r, line in enumerate(para):
                hit = (p, q, r, len(line) - 1) in marked
                for k in ("all", *(("continuing",) if r < len(para) - 1 else ())):
                    out[k][0] += hit; out[k][1] += 1
    return out


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out, p, seed = Path(sys.argv[5]).resolve(), float(sys.argv[7]), int(sys.argv[8])
    name = f"p{round(p * 100)}_seed{seed}"
    out.mkdir(parents=True, exist_ok=True); (ROOT / "runs").mkdir(parents=True, exist_ok=True)
    if p:
        assert json.loads((ROOT / "controls.json").read_text())["pass"], "control-failed"
    record = ROOT / "runs" / f"{name}.json"
    t0 = time.time()
    hand = Hand(p, seed)
    make, V, dump, layout = desk(out, hand)
    try: T, recovered, extra = make("B", seed)
    except (RuntimeError, ValueError) as e:
        record.write_text(json.dumps({"undecodable": str(e)}, indent=1) + "\n"); sys.exit(f"{name} {e}")
    stem = out / name
    Path(f"{stem}.lines.jsonl").write_text(dump(T)); Path(f"{stem}.layout.json").write_text(layout(T))
    x = {"p": p, "seed": seed, "sha256": {e: sha(Path(f"{stem}{e}")) for e in (".lines.jsonl", ".layout.json")},
         "recovered": recovered, **extra, "log": dict(hand.log), "finals": finals(T, hand.marked),
         "words": sum(len(ln) for pg in T for para in pg for ln in para), "lines": sum(len(para) for pg in T for para in pg),
         **V.measure(T, "B")}
    x["sound"] = bool(S.sound(x))
    x["misses"] = T448.misses(x["t448"], json.loads((S.RES / "t595/runs_B.json").read_text())["voynich"]["t448"])
    import t695_run as D
    paragraphs, x["miscounted"] = D.stored(lambda path: Path(path).read_bytes(), str(stem))
    x["D"] = D.measure(paragraphs)
    if not p:
        x["identical"] = [Path(f"{stem}{e}").read_bytes() == (S.RES / f"t595/B_seed{seed}{e}").read_bytes()
                          for e in (".lines.jsonl", ".layout.json")]
    x["seconds"] = round(time.time() - t0)
    record.write_text(json.dumps(x, indent=1) + "\n")
    print(name, x.get("identical"), round(x["D"]["d"], 4), round(recovered, 4), x["sound"], x["misses"], x["log"],
          x["finals"], f"{x['seconds']}s", flush=True)
