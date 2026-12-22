"""T478: the scribe reads the next word of his exemplar before he finishes the current one. Plan: results/t478/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t478_look.py REPO BIBLES WORK DL OUTDIR SLOTDL A|B controls|write P [P ...]
P is the chance of the lookahead habit (0 reproduces T595)."""
import collections, json, os, random, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t478_boot as BOOT  # noqa: E402

BOOT.point(sys.argv[1])
import t595_two_scribes as T595  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402

RES = HERE.parent / "results"
SEEDS = T595.SEEDS


class Tracked(list):
    """The plaintext units, remembering which index was read last."""
    pos = -1

    def __getitem__(self, i):
        if type(i) is int: self.pos = i
        return list.__getitem__(self, i)


class Look:
    p, units, coin, stats = 0.0, None, None, None
    W = {}


LOOK = Look()


def install(L):
    """Wrap the spelling step and the page placement of the T595 scribe of section L. Call after desk_a or desk_b."""
    import t461_naibbe_state as N
    import t525_table_nearest as H
    import t504_deck_fusion as R
    F = R.F
    base = N.Scribe.__mro__[1]
    inner = base.word

    def weights(units):
        """How often the junction chart sends a last-glyph class to each first glyph, over the plaintext's units, on the
        tables now on the desk."""
        hit = LOOK.W.get(id(N.G))
        if hit and hit[0] is N.G: return hit[1]
        counts, w = collections.Counter(list.__iter__(units)), collections.Counter()
        for c in N.CLASSES:
            t = N.TAB[c]
            if t not in N.TABLES: continue
            for v, n in counts.items():
                w[c, first(v, t)] += n
        LOOK.W[id(N.G)] = (N.G, w)
        return w

    def first(v, t):
        return N.glyphs(N.G[f"{'unigram' if len(v) == 1 else 'prefix'}_{t}_{v[0]}"])[0]

    def pair(g, nxt, w):
        """Count of the (class of the last glyph, first glyph) pair his junction gives before the next unit."""
        c = N.cls(g[-1]); t = N.TAB[c]
        return w[c, first(nxt, t)] if t in N.TABLES else 0

    def word(self, unit, last):
        u = LOOK.units
        if u is None or getattr(self, "hist", None) is None: return inner(self, unit, last)
        pos = u.pos
        if pos + 1 >= len(u): return inner(self, unit, last)
        nxt = list.__getitem__(u, pos + 1)
        peek = random.Random(); peek.setstate(self.rnd.getstate())
        rule_on = last is not None and self.q and peek.random() < self.q
        plain = inner(self, unit, last)
        rule = self.table(N.cls(last), "unigram" if len(unit) == 1 else "prefix", unit[0]) if rule_on else None
        cands = H.allowed(unit, rule)
        w = weights(u)
        scores = [pair(c[1], nxt, w) for c in cands]
        top = max(scores)
        tied = [c[0] for c, s in zip(cands, scores) if s == top]
        pick = plain if plain in tied else tied[0]
        LOOK.stats[pos] = (len(cands), len({c[1][-1] for c in cands}), len({N.cls(c[1][-1]) for c in cands}),
                           pick != plain, len(set(scores)) > 1)
        if LOOK.p and LOOK.coin.random() < LOOK.p: return pick
        return plain

    def wrap(place):
        def placed(units, q, seed, f):
            LOOK.units, LOOK.stats = Tracked(units), {}
            LOOK.coin = random.Random(f"look {seed}")
            try: return place(LOOK.units, q, seed, f)
            finally: LOOK.units = None
        return placed

    base.word = word
    if L == "A": F.place = wrap(F.place)
    else:
        import t579_tables_lift_cap as E
        E.place = wrap(E.place)


def shares(stats):
    """Shares of tokens by what the tables allow, and by what the habit would change."""
    n = len(stats)
    if not n: return {}
    return {"tokens": n, "more than one spelling": sum(s[0] > 1 for s in stats.values()) / n,
            "more than one ending glyph": sum(s[1] > 1 for s in stats.values()) / n,
            "more than one ending class": sum(s[2] > 1 for s in stats.values()) / n,
            "endings differ in pair count": sum(s[4] for s in stats.values()) / n,
            "habit would change the spelling": sum(s[3] for s in stats.values()) / n}


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out, L, stage, ps = Path(sys.argv[5]).resolve(), sys.argv[7], sys.argv[8], [float(x) for x in sys.argv[9:]]
    out.mkdir(parents=True, exist_ok=True)
    make, V, dump, layout = {"A": T595.desk_a, "B": T595.desk_b}[L](out)
    install(L)
    arm = L
    ref = lambda seed: RES / f"t595/{L}_seed{seed}"
    voy = json.loads((RES / f"t595/runs_{L}.json").read_text())["voynich"]

    for p in ps:
        LOOK.p = p
        tag = f"p{round(p * 100):03d}"
        (out / tag).mkdir(exist_ok=True)
        runs = {}
        for seed in SEEDS:
            try: T, recovered, extra = make(arm, seed)
            except (RuntimeError, ValueError) as e:
                runs[f"{L}_seed{seed}"] = {"undecodable": str(e)}; print(L, tag, seed, "undecodable", e, flush=True); continue
            lines, lay = dump(T), layout(T)
            stem = out / tag / f"{L}_seed{seed}"
            Path(f"{stem}.lines.jsonl").write_text(lines); Path(f"{stem}.layout.json").write_text(lay)
            x = {"recovered": recovered, **extra, "habit": shares(LOOK.stats)}
            if stage == "controls":
                x["identical to T595"] = [lines == Path(f"{ref(seed)}.lines.jsonl").read_text(),
                                          lay == Path(f"{ref(seed)}.layout.json").read_text()]
            else:
                words = V.SC.words(T)
                x.update(V.measure(T, L), mean_len=sum(map(len, words)) / len(words))
                x["misses"] = T448.misses(x["t448"], voy["t448"])
            x["sound"] = T595.sound(x)
            runs[f"{L}_seed{seed}"] = x
            (out / f"runs_{L}_{tag}_{stage}.json").write_text(json.dumps(runs, indent=1) + "\n")
            print(L, tag, seed, round(recovered, 4), x.get("identical to T595"), x["sound"],
                  round(x["habit"].get("habit would change the spelling", 0), 3), flush=True)
