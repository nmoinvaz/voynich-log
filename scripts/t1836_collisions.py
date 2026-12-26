"""T1836: how many four-table codes would share a core if an end glyph of the spelling were overwritten.
Usage: python3 -B t1836_collisions.py REPO BIBLES WORK DL"""
import collections, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t461_naibbe_state as N  # noqa: E402

TABLES = ("alpha", "beta1", "beta2", "beta3")

if __name__ == "__main__":
    cipher, _ = N.load_archive(Path(sys.argv[1]))
    spelled = {c: tuple(N.glyphs(s)) for c, s in cipher.placeholder_to_glyph.items() if c.split("_")[1] in TABLES}
    print("codes", len(spelled))
    for name, core in (("first off", lambda g: g[1:]), ("last off", lambda g: g[:-1]), ("both off", lambda g: g[1:-1])):
        letters = collections.defaultdict(set)
        for c, g in spelled.items(): letters[c.split("_")[0], core(g)].add(c.split("_")[2])
        shared = sum(len(letters[c.split("_")[0], core(g)]) > 1 for c, g in spelled.items())
        print(f"{name}: {shared} codes share a core with another letter of the same column")
