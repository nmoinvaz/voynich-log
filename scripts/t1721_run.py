"""One B text with my own margin step on the inherited T595 pair.
Usage: PYTHONHASHSEED=n python3.14 -B -s t1721_run.py REPO DL SCRATCH P SEED RECORD"""
import collections
import hashlib
import importlib.util
import inspect
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1721_measure as M  # noqa: E402

repo, dl, scratch = (Path(a).resolve() for a in sys.argv[1:4])
p, seed, record = float(sys.argv[4]), int(sys.argv[5]), Path(sys.argv[6])
out = scratch / f"desk_p{round(p * 100)}_{seed}"
out.mkdir(parents=True, exist_ok=True)
sys.argv = [sys.argv[0], str(repo), str(dl / "bible"), str(scratch), str(dl), str(out), str(dl)]

import t595_two_scribes as pair  # noqa: E402

EDITS = (
    ("x = N.glyphs(sc.word(u, last))\n", "x = MARGIN.unit(sc, u, last, down)\n"),
    ("if not down and cur and cl + len(x) > w * scale:\n",
     "if not down and cur and cl + len(x) > w * scale: x = MARGIN.fit(sc, u, last, x, w * scale - cl)\n"
     "                if not down and cur and cl + len(x) > w * scale:\n"),
    ("down = not pen.random() < LIFT.chance(part[-1], prefix)\n",
     "MARGIN.note(len(Out), len(pg), len(lines), len(cur) - 1); down = not pen.random() < LIFT.chance(part[-1], prefix)\n"),
)


class Margin:
    def __init__(self):
        self.rng = random.Random(f"margin {seed}")
        self.short, self.marked, self.count = False, set(), collections.Counter()

    def spell(self, sc, u, last):
        sc.short = self.short
        x = N.glyphs(sc.word(u, last))
        sc.short = False
        return x

    def unit(self, sc, u, last, down):
        self.short = self.short and down
        return self.spell(sc, u, last)

    def fit(self, sc, u, last, normal, room):
        self.count["overruns"] += 1
        if not p or self.rng.random() >= p:
            return normal
        self.count["looked"] += 1
        streams = (sc.rnd, sc.coin, sc.alter)
        states, deck = [s.getstate() for s in streams], list(sc.deck)
        self.short = True
        x = self.spell(sc, u, last)
        if len(x) <= room:
            self.count["fitted"] += 1
            return x
        self.short = False
        for s, state in zip(streams, states):
            s.setstate(state)
        sc.deck = deck
        return normal

    def note(self, *where):
        if self.short:
            self.marked.add(where)


def shortest_habit():
    base = N.Scribe.__mro__[1]
    usual = base.word

    def word(self, unit, last):
        if not getattr(self, "short", False):
            return usual(self, unit, last)
        rule = None
        if last is not None and self.q and self.rnd.random() < self.q:
            rule = self.table(N.cls(last), "unigram" if len(unit) == 1 else "prefix", unit[0])
        return min(H.allowed(unit, rule), key=lambda c: len(c[1]))[0]

    base.word = word


margin = Margin()
make, V, dump, layout = pair.desk_b(out)
import t525_table_nearest as H  # noqa: E402
import t580_soft_cap_run_on as R  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402

N = H.N
spec = importlib.util.spec_from_file_location("t1721_t579", HERE / "t579_tables_lift_cap.py")
t579 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t579)
inherited = R.compiled


def with_margin(fn, swaps, space):
    if fn is not t579.place:
        return inherited(fn, swaps, space)
    source = inspect.getsource(fn)
    for old, new in (*swaps, *EDITS):
        assert source.count(old) == 1, old
        source = source.replace(old, new)
    space["MARGIN"] = margin
    exec(compile(source, "place with a margin", "exec"), space)


R.compiled, R.E.place = with_margin, t579.place
R.E.place = R.patched()
R.compiled = inherited
shortest_habit()

text, recovered, extra = make("B", seed)
lines_dump, layout_dump = dump(text), layout(text)
blocks = [(i, [["".join(w) for w in line] for line in para]) for i, page in enumerate(text) for para in page]
# trait values and the trait band test are inherited, not recounted
measured = V.measure(text, "B")
voy = json.loads((HERE.parent / "results/t595/runs_B.json").read_text())["voynich"]["t448"]
hits = total = 0
for i, page in enumerate(text):
    for j, para in enumerate(page):
        for k, line in enumerate(para[:-1]):
            total += 1
            hits += (i, j, k, len(line) - 1) in margin.marked
result = {
    "p": p, "seed": seed, **M.measure(blocks, M.vocabulary(blocks)),
    "misses": sorted(T448.misses(measured["t448"], voy)), "traits": sorted(voy),
    "respelled": hits / total, "respelled_hits": hits, "continuing": total,
    "recovered": recovered, "shared": extra["shared"], "edges_changed": extra["edges_changed"],
    "over_cap": extra.get("over_cap", 0), **margin.count,
    "sha_lines": hashlib.sha256(lines_dump.encode()).hexdigest(),
    "sha_layout": hashlib.sha256(layout_dump.encode()).hexdigest(),
    "equals_t595": [s == (HERE.parent / f"results/t595/B_seed{seed}{e}").read_text()
                    for s, e in ((lines_dump, ".lines.jsonl"), (layout_dump, ".layout.json"))] if not p else None,
}
record.write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
print(p, seed, f"{result['D']:+.4f}", result["misses"], result["equals_t595"], flush=True)
