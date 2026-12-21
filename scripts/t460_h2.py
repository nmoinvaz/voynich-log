"""T460: the h2/H1 gate in two EVA alphabets, single characters and glyph tokens.

A candidate written in EVA passes only if h2 is within .15 bit of Voynich ZL paragraph text in both,
at the same token count. Controls: plain Latin must fail and Naibbe must pass, else no verdicts.

Usage: t460_h2.py REPO BIBLES WORK DL study OUT.md
       t460_h2.py REPO BIBLES WORK DL score FILE.lines.jsonl ...   files must hold EVA symbols

Run `score` only on EVA text: the verdict means nothing for another alphabet."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
import gates as G  # noqa: E402
import t456_gates as T  # noqa: E402
from t456_replicate import loci  # noqa: E402

TOL = .15


def chars(lines): return [[list("".join(w)) for w in ln] for ln in lines]


def glyphs(lines): return [[vx.glyphs("".join(w)) for w in ln] for ln in lines]


def measure(lines, ref, eva):
    """(n, {alphabet: (h1, h2, Voynich h1, Voynich h2)}); other scripts keep their own symbols."""
    n = min(T.tokens(lines), T.tokens(ref)); C, V = G.first(lines, n), G.first(ref, n)
    out = {}
    for name, f in (("single", chars), ("glyph", glyphs)):
        c, v = (f(C) if eva else C), f(V)
        out[name] = (G.h1(c), G.h2(c), G.h1(v), G.h2(v))
    return n, out


def passes(m): return all(abs(h2 - v2) <= TOL for _, h2, _, v2 in m.values())


HEAD = ["| Text | n | H1 single | h2 single | Voynich h2 | H1 glyph | h2 glyph | Voynich h2 | Verdict |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|"]


def row(name, n, m, verdict):
    s, g = m["single"], m["glyph"]
    return (f"| {name} | {n:,} | {s[0]:.3f} | {s[1]:.3f} | {s[3]:.3f} | {g[0]:.3f} | {g[1]:.3f} | {g[3]:.3f} | {verdict} |")


def study(dl, out):
    P = T.panel(dl); ref = P["Voynich ZL"]
    res, lines = {}, ["## T460: h2/H1 gate in two alphabets", "", f"Pass = h2 within {TOL} bit of Voynich ZL in both alphabets.", "", "### Controls", ""] + HEAD

    def add(name, verdict=None, eva=True):
        n, m = measure(P[name], ref, eva); res[name] = {"n": n, "eva": eva, **{k: list(v) for k, v in m.items()}}
        v = verdict(m) if verdict else "not gated"
        lines.append(row(name, n, m, v)); print(lines[-1], flush=True)
        return passes(m)

    latin = [add(x, lambda m: "pass" if passes(m) else "fail", eva=False) for x in ("Latin Bible plain", "Latin Pliny plain")]
    nb = add("Naibbe", lambda m: "pass" if passes(m) else "fail")
    ok = nb and not any(latin)
    lines += ["", f"Controls pass: {ok}" + ("" if ok else " (gate miscalibrated; no further verdicts)"), "", "### Other texts", ""] + HEAD
    gated = (lambda m: "pass" if passes(m) else "fail") if ok else (lambda m: "no verdict")
    for name in ("Timm", "Timm poured"): add(name, gated)
    for name in ("Voynich ZL", "Voynich ZL A", "Voynich ZL B", "IT2a (EVA)"): add(name)
    for name in P:
        if name not in res: add(name, eva=False)
    s, g = res["GC2a (v101)"]["single"], res["Voynich ZL"]
    lines += ["", "### Spread across readings of the manuscript", "",
              "| Reading | h2 | H1 |", "|---|---:|---:|",
              f"| ZL, EVA single characters | {g['single'][1]:.3f} | {g['single'][0]:.3f} |",
              f"| ZL, EVA glyph tokens | {g['glyph'][1]:.3f} | {g['glyph'][0]:.3f} |",
              f"| IT2a, EVA single characters | {res['IT2a (EVA)']['single'][1]:.3f} | {res['IT2a (EVA)']['single'][0]:.3f} |",
              f"| IT2a, EVA glyph tokens | {res['IT2a (EVA)']['glyph'][1]:.3f} | {res['IT2a (EVA)']['glyph'][0]:.3f} |",
              f"| GC2a, v101 characters | {s[1]:.3f} | {s[0]:.3f} |"]
    out.write_text("\n".join(lines) + "\n")
    out.with_suffix(".json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4])
    if sys.argv[5] == "study":
        study(Path(sys.argv[4]), Path(sys.argv[6]))
    else:
        files = [(Path(f).name.removesuffix(".lines.jsonl"), T.load(f)) for f in sys.argv[6:]]
        for title, lang in (("Against ZL all (verdict)", None), ("Against Currier A", "A"), ("Against Currier B", "B")):
            ref = T.voynich(lang); print("\n".join(["", f"### {title}", ""] + HEAD), flush=True)
            for name, lines in files:
                n, m = measure(lines, ref, True)
                print(row(name, n, m, "pass" if passes(m) else "fail"), flush=True)
