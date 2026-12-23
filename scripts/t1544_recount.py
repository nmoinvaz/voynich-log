"""T1544: independent recount of T283 (S79 scribe with the previous page in place of the fixed pool).

Usage: t1544_recount.py RESEARCH DL OUT [--part rows|measures|one] [--variants a,b]
"""
import argparse
import ctypes
import hashlib
import inspect
import json
import os
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEEDS = (11, 12, 13)
VS = (0.0, 0.5, 0.9, 1.0)
FALLBACK = "if src is None: src = r.choices(mots_r, poids)[0]"


def low_priority():
    if os.name == "nt":
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
    else:
        os.nice(10)


def words_of(page):
    return [w for line in page for w in line]


def fallback(variant, v):
    """The scribe's fallback word. `pages` holds the finished pages only."""
    def pick(r, pages, mots_r, poids):
        if variant == "firstdraw":
            use = r.random() < v and bool(pages)
        elif variant == "nodraw0":
            use = bool(pages) and v > 0 and r.random() < v
        else:
            use = bool(pages) and r.random() < v
        if not use:
            return r.choices(mots_r, poids)[0]
        prev = words_of(pages[-1])
        if variant == "types":
            prev = list(dict.fromkeys(prev))
        return r.choice(prev)
    return pick


def scribe(F1, variant, v):
    src = inspect.getsource(F1.fabriquer)
    assert src.count(FALLBACK) == 1
    env = dict(F1.__dict__)
    env["pick"] = fallback(variant, v)
    exec(src.replace(FALLBACK, "if src is None: src = pick(r, pages, mots_r, poids)"), env)
    return env["fabriquer"]


def digest(pages):
    return hashlib.sha256(json.dumps(pages).encode()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("research")
    ap.add_argument("dl")
    ap.add_argument("out")
    ap.add_argument("--part", choices=("rows", "measures", "one"), default="rows")
    ap.add_argument("--variants", default="tokens")
    a = ap.parse_args()
    low_priority()
    sys.dont_write_bytecode = True
    research = Path(a.research).resolve()
    fab = research / "research/2026-12-19-fabrication"
    sys.path.insert(0, str(HERE))
    # the ledger loaders read four paths from sys.argv at import; mx.setup then sets the real ones
    argv, sys.argv = sys.argv, [sys.argv[0], str(research), a.dl, "unused", a.dl]
    import mx
    mx.setup(str(research), str(Path(a.dl).resolve()))
    sys.path.insert(0, str(fab))
    import fabriquer as F1
    import fabriquer2 as F2
    import fabriquer3 as F3
    import t280_s79_pages as T280
    sys.argv = argv

    R = json.loads((fab / "REGLAGES3.json").read_text())
    INT = json.loads((fab / "INTERVALLES2.json").read_text())["B"]
    B = F3.B
    mep, res, vocab = F2.section("B", R["reserve"])
    F3.CHAINE.clear()
    F3.CHAINE.update(F3.apprendre(res))

    def measures(pages):
        m = B.mesurer(pages)
        made = [w for p in pages for w in words_of(p)]
        m["mots_existants"] = round(sum(w in vocab for w in made) / len(made), 4)
        m["formes_existantes"] = round(sum(w in vocab for w in set(made)) / len(set(made)), 4)
        return m, F2.note(m, INT)[0]

    def row(name, pages):
        r = T280.row(name, pages)
        return dict(style=r["style"], share=r["share"], rise=r["rise"], cv=r["cv"], gm=r["gm"])

    out = dict(part=a.part, hashseed=os.environ.get("PYTHONHASHSEED"), python=sys.version.split()[0],
               layout_pages=len(mep), layout_words=sum(map(sum, mep)), pool=len(res), texts=[])
    if a.part == "rows":
        V = B.voynich("ZL", "B")
        shuffled = list(V)
        random.Random(3).shuffle(shuffled)
        out["voynich"] = row("voynich", V)
        out["shuffled"] = row("shuffled", shuffled)

    for variant in a.variants.split(","):
        vs = (0.0,) if variant == "nodraw0" else (0.5, 0.9, 1.0) if variant == "types" else VS
        for v in vs:
            for seed in SEEDS:
                t = time.time()
                pages = scribe(F1, variant, v)(mep, res, R, seed)
                rec = dict(variant=variant, v=v, seed=seed, sha256=digest(pages))
                if variant == "nodraw0":
                    rec["equals_s79"] = pages == F1.fabriquer(mep, res, R, seed)
                if a.part != "measures":
                    rec.update(row(f"{variant} v {v} seed {seed}", pages))
                m, missed = measures(pages)
                rec.update(measures=m, missed=missed)
                out["texts"].append(rec)
                print(variant, v, seed, "misses", len(missed), f"{time.time() - t:.0f}s", file=sys.stderr, flush=True)
                if a.part == "one":
                    break
            if a.part == "one":
                break
        if a.part == "one":
            break

    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", newline="\n")


if __name__ == "__main__":
    main()
