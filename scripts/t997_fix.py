"""T997: run a script with one profile fix patched in. Usage: t997_fix.py FIX SCRIPT ARGS..."""
import math
import random
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def shuffle(self, x):
    """random.shuffle with _randbelow written out; same draws."""
    getrandbits = self.getrandbits
    n = len(x)
    k = n.bit_length()
    low = 1 << k >> 1
    for i in range(n - 1, 0, -1):
        if i + 1 < low:
            k -= 1
            low >>= 1
        j = getrandbits(k)
        while j > i:
            j = getrandbits(k)
        x[i], x[j] = x[j], x[i]


def one_off(a, b):
    n = len(a) - len(b)
    if n > 1 or n < -1 or a == b:
        return False
    if not n:
        d = 0
        for x, y in zip(a, b):
            if x != y:
                if d:
                    return False
                d = 1
        return d == 1
    if n > 0:
        a, b = b, a
    i = 0
    for x in a:
        if x != b[i]:
            break
        i += 1
    return a[i:] == b[i + 1:]


def near_sets(seqs, lev1):
    """For each type, the types lev1 accepts, found through shared one-deletion keys."""
    keys = []
    holders = {}
    for i, seq in enumerate(seqs):
        t = tuple(seq)
        keys.append({t, *(t[:j] + t[j + 1:] for j in range(len(t)))})
        for key in keys[i]:
            holders.setdefault(key, []).append(i)
    return [{b for key in keys[a] for b in holders[key] if lev1(seq, seqs[b])} for a, seq in enumerate(seqs)]


def run_with_near_sets(path):
    """t920 with the near-word lookup in one big dict replaced by a small set per type."""
    source = path.read_text()
    for old, new in (("    near_cache = {}\n", "    near_cache = {}\n    near = near_sets(seqs, lev1)\n"),
                     ("(a == b or is_near(a, b))", "b in near[a]")):
        assert source.count(old) == 1, old
        source = source.replace(old, new)
    scope = {"__name__": "__main__", "__file__": str(path), "near_sets": near_sets}
    exec(compile(source, str(path), "exec"), scope)


def pruned_nearest():
    """t525's habit word, skipping recent words whose length alone rules them out."""
    import t525_table_nearest as H

    def hook():
        base = H.N.Scribe.__mro__[1]
        plain = base.word

        def word(self, unit, last):
            if not (H.P.HABIT["h"] and getattr(self, "hist", None) and self.coin.random() < H.P.HABIT["h"]):
                return plain(self, unit, last)
            H.COUNT["habit"] += 1
            if H.MODE["reading"] == "table":
                H.COUNT["no choice"] += 1
                return plain(self, unit, last)
            rule = None
            if last is not None and self.q and self.rnd.random() < self.q:
                rule = self.table(H.N.cls(last), "unigram" if len(unit) == 1 else "prefix", unit[0])
            c = H.allowed(unit, rule)
            H.COUNT["no choice"] += len(c) == 1
            distance = H.P.distance
            best_d = best_age = math.inf
            found = None
            for spelling, glyphs in c:
                size = len(glyphs)
                for age, h in enumerate(reversed(self.hist)):
                    floor = abs(size - len(h))
                    if floor > best_d or floor == best_d and age >= best_age:
                        continue
                    d = distance(glyphs, h)
                    if d < best_d or d == best_d and age < best_age:
                        best_d, best_age, found = d, age, spelling
            return found

        base.word = word

    H.hook = hook


fix, script, *args = sys.argv[1:]
if fix in ("one_off", "nearest"):
    home = Path.home() / "Source"
    dl = f"{home}/voynich-log/dl"
    out = Path(args[1]).resolve() / "res" / args[0]
    out.mkdir(parents=True, exist_ok=True)
    # the old scripts read these at import
    sys.argv = [args[0], f"{home}/voynich-research", f"{dl}/bible", str(HERE), dl, str(out), dl, "step"]
if fix == "shuffle":
    random.Random.shuffle = shuffle
elif fix == "one_off":
    import anomaly_map
    anomaly_map.one_off.__code__ = one_off.__code__
elif fix == "nearest":
    pruned_nearest()
else:
    assert fix in ("none", "near_sets"), fix
sys.argv = [str(HERE / script), *args]
if fix == "near_sets":
    run_with_near_sets(HERE / script)
else:
    runpy.run_path(sys.argv[0], run_name="__main__")
