"""T649: T595's scribes, free to choose how they open a line. Plan: results/t649/plan.md.
Usage: PYTHONHASHSEED=0 python -P -s -B t649_openers.py REPO BIBLES WORK DL OUTDIR SLOTDL A|B none|plant|a|b|c SEED"""
import collections, importlib.util, inspect, json, os, random, re, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t595_two_scribes as S  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402
from t549_glance_habits import N, U, options  # noqa: E402

GLYPHS, OTHER, BAND = ("y", "t", "ch"), "other", .20
SEEDS, FREE = S.SEEDS, ("a", "b", "c")


def targets(L):
    """T632's ZL3b counts on later lines: glyph -> (opening, all)."""
    rows = re.findall(rf"^\| {L} \| Paragraph later \| (\w+) \| ZL3b \| (\d+)/(\d+) \|", (S.RES / "t632/t632.md").read_text(), re.M)
    out = {g: (int(k), int(n)) for g, k, n in rows}
    assert tuple(out) == GLYPHS
    return out


def kind(x): return x[0] if x[0] in GLYPHS else OTHER


class Hand:
    """What the scribe has in view at a line start: his tally, the word in hand and the next one."""

    def __init__(self, arm, L):
        self.arm, self.target = arm, {g: k / n for g, (k, n) in targets(L).items()}

    def start(self, seed):
        self.rng = random.Random(f"open {seed}")
        self.opens, self.total = collections.Counter(), collections.Counter()
        self.log, self.menus, self.squeezed, self.seen = collections.Counter(), [], False, set()

    def close(self, lines, cur):
        self.squeezed = False
        if not lines: return
        self.opens[kind(cur[0])] += 1
        self.total.update(map(kind, cur))

    def distance(self, opens, inside=(), line=()):
        """How far the shares lie from the target once these words are written too; line is the open later line."""
        out = 0.0
        for g, want in self.target.items():
            k = self.opens[g] + (opens == g) + (bool(line) and kind(line[0]) == g)
            n = self.total[g] + (opens == g) + inside.count(g) + sum(kind(x) == g for x in line)
            if n: out += abs(k / n - want) / want
        return out

    def spellings(self, unit, default):
        out = [(w, s, x) for w, s, x in options(unit, None)]
        if self.arm == "plant": out += [(1, g + "".join(default[1:]), (g, *default[1:])) for g in GLYPHS]
        return out

    def firsts(self, unit, default):
        """Kinds of opening he can give this word."""
        own = {kind(default)}
        return own | {kind(x) for _, _, x in self.spellings(unit, default)} if self.arm in ("a", "c", "plant") else own

    def breaks(self, sc, lines, cur, u, x, cl, room, following):
        over = cl + len(x) > room
        if self.arm not in ("b", "c"): return over
        if self.squeezed: return True
        if following is None: return over
        keep = sc.rnd.getstate(), sc.coin.getstate(), sc.alter.getstate(), list(sc.deck), sc.hist.copy()

        def restore():
            sc.rnd.setstate(keep[0]); sc.coin.setstate(keep[1]); sc.alter.setstate(keep[2]); sc.deck = list(keep[3]); sc.hist = keep[4].copy()

        sc.hist.append(x)
        x2 = N.glyphs(sc.word(following, x[-1]))
        if not over and cl + len(x) + len(x2) <= room:
            restore(); return False
        next_opens = N.glyphs(sc.word(following, None))
        restore()
        this_opens = N.glyphs(sc.word(u, None))
        restore()
        line = cur if lines else ()
        self.seen |= self.firsts(u, this_opens) | self.firsts(following, next_opens)
        now = min(self.distance(g, (kind(x2),), line) for g in self.firsts(u, this_opens))
        after = min(self.distance(g, (kind(x),) if lines else (), line) for g in self.firsts(following, next_opens))
        if not over:
            self.log["looked early"] += 1; self.log["broke early"] += now < after
            return now < after
        self.log["looked late"] += 1
        if after < now: self.squeezed = True; self.log["squeezed in"] += 1
        return not self.squeezed

    def open(self, sc, u):
        x = N.glyphs(sc.word(u, None))
        self.menus.append((len({o[0] for _, _, o in options(u, None)}), *(any(o[0] == g for _, _, o in options(u, None)) for g in GLYPHS[:2]),
                           any(o[0] != "ch" for _, _, o in options(u, None)), "y" in self.seen | self.firsts(u, x), "t" in self.seen | self.firsts(u, x)))
        self.seen = set()
        if self.arm in ("a", "c", "plant"):
            far = {g: self.distance(g) for g in self.firsts(u, x)}
            best = min(far.values())
            if far[kind(x)] > best:
                c = [o for o in self.spellings(u, x) if far[kind(o[2])] == best]
                sc.forced = self.rng.choices(c, [o[0] for o in c])[0][1]
                x = N.glyphs(sc.word(u, None)); self.log["respelled"] += 1
        read = U.parse("".join(x)) or next(iter(U.restorations(x)), None)
        self.log["opener misread"] += read != u
        return x


def hook():
    """A spelling he has settled on is the one he writes; his last-glyph change still comes after."""
    base = N.Scribe.__mro__[1]
    inner = base.word
    base.word = lambda self, unit, last: self.__dict__.pop("forced", None) or inner(self, unit, last)


SWAPS = {
    "A": (("T, truth, i, last = [], [], 0, None\n", "T, truth, i, last = [], [], 0, None; HAND.start(seed)\n"),
          ("if cur and cl + len(x) > w * scale:", "if cur and HAND.breaks(sc, lines, cur, u, x, cl, w * scale, units[i] if i < len(units) and count + 1 < n else None):"),
          ("lines.append(cur); cur, cl = [], 0\n", "HAND.close(lines, cur); lines.append(cur); cur, cl = [], 0\n"),
          ("x = N.glyphs(sc.word(u, None))\n", "x = HAND.open(sc, u)\n"),
          ("lines.append(cur); pg.append(lines)\n", "HAND.close(lines, cur); lines.append(cur); pg.append(lines)\n")),
    "B": (("Out, truth, i, last = [], [], 0, None\n", "Out, truth, i, last = [], [], 0, None; HAND.start(seed)\n"),
          ("if not down and cur and cl + len(x) > w * scale:", "if not down and cur and HAND.breaks(sc, lines, cur, u, x, cl, w * scale, units[i] if i < len(units) and count + 1 < n else None):"),
          ("lines.append(cur); W.SIZES.update(size); HALF.update(half); cur, size, half, cl = [], [], [], 0\n",
           "HAND.close(lines, cur); lines.append(cur); W.SIZES.update(size); HALF.update(half); cur, size, half, cl = [], [], [], 0\n"),
          ("x = N.glyphs(sc.word(u, None))\n", "x = HAND.open(sc, u)\n"),
          ("lines.append(cur); W.SIZES.update(size); HALF.update(half); pg.append(lines)\n",
           "HAND.close(lines, cur); lines.append(cur); W.SIZES.update(size); HALF.update(half); pg.append(lines)\n"))}


def patched(source, swaps, space):
    for old, new in swaps:
        assert source.count(old) == 1, old
        source = source.replace(old, new)
    exec(compile(source, "place with a hand at the line start", "exec"), space)
    return space["place"]


def desk(L, out, hand):
    make, V, dump, layout = {"A": S.desk_a, "B": S.desk_b}[L](out)
    if L == "A":
        import t521_nearest_spelling as P
        assert P.F.place is P.place
        P.F.place = patched(inspect.getsource(P.place), SWAPS["A"], {**P.__dict__, "HAND": hand})
    else:
        import t580_soft_cap_run_on as R
        spec = importlib.util.spec_from_file_location("t579_unpatched", HERE / "t579_tables_lift_cap.py")
        fresh = importlib.util.module_from_spec(spec); spec.loader.exec_module(fresh)
        plain = R.compiled

        def compiled(fn, swaps, space):
            if fn is not fresh.place: return plain(fn, swaps, space)
            space["HAND"] = hand
            patched(inspect.getsource(fn), (*swaps, *SWAPS["B"]), space)

        R.compiled, R.E.place = compiled, fresh.place
        R.E.place = R.patched()
        R.compiled = plain
    hook()
    return make, V, dump, layout


def later(T): return [ln for pg in T for para in pg for ln in para[1:]]


def counts(lines):
    """glyph -> (words opening a line, all words) for the three glyphs."""
    return {g: (sum(ln[0][0] == g for ln in lines), sum(w[0] == g for ln in lines for w in ln)) for g in GLYPHS}


def share(c): return c[0] / c[1] if c[1] else None


def close_to(got, want): return got is not None and abs(got - want) <= BAND * want


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out, L, arm, seed = Path(sys.argv[5]).resolve(), sys.argv[7], sys.argv[8], int(sys.argv[9])
    for d in (*FREE, "runs"): (out / d).mkdir(parents=True, exist_ok=True)
    record = out / "runs" / f"{L}_{arm}_seed{seed}.json"
    if arm in FREE:
        gate = json.loads((out / "controls.json").read_text())
        if not gate["pass"]: sys.exit("control-failed")
    t0 = time.time()
    hand = Hand(arm, L)
    make, V, dump, layout = desk(L, out, hand)
    try: T, recovered, extra = make(L, seed)
    except (RuntimeError, ValueError) as e:
        record.write_text(json.dumps({"undecodable": str(e)}, indent=1) + "\n"); sys.exit(f"{L} {arm} {seed} {e}")
    lines = later(T)
    every = [ln for pg in T for para in pg for ln in para]
    now = counts(lines)
    x = {"later": now, "all": counts(every), "lines": len(every), "later_lines": len(lines), "words": sum(map(len, every)),
         "tally_agrees": all(now[g] == (hand.opens[g], hand.total[g]) for g in GLYPHS), "starts_seen": len(hand.menus),
         "log": dict(hand.log), "menus": hand.menus, "recovered": recovered, **extra}
    x["reads_back"] = S.sound(x) and not hand.log["opener misread"]
    if arm == "none":
        x["identical"] = [dump(T) == (S.RES / f"t595/{L}_seed{seed}.lines.jsonl").read_text(),
                          layout(T) == (S.RES / f"t595/{L}_seed{seed}.layout.json").read_text()]
    if arm in FREE:
        stem = out / arm / f"{L}_seed{seed}"
        Path(f"{stem}.lines.jsonl").write_text(dump(T)); Path(f"{stem}.layout.json").write_text(layout(T))
    if arm != "plant":
        x |= V.measure(T, L)
        x["misses"] = T448.misses(x["t448"], json.loads((S.RES / f"t595/runs_{L}.json").read_text())["voynich"]["t448"])
    x["seconds"] = round(time.time() - t0)
    record.write_text(json.dumps(x) + "\n")
    print(L, arm, seed, {g: f"{share(c):.1%}" for g, c in now.items()}, "of", {g: f"{v:.1%}" for g, v in hand.target.items()}, x.get("identical"),
          x.get("misses"), round(recovered, 4), x["reads_back"], x["tally_agrees"], x["starts_seen"] == x["later_lines"], x["log"], f"{x['seconds']}s", flush=True)
