import random
import re
import statistics
import sys
from pathlib import Path

GLYPH = re.compile("ckh|cth|cph|cfh|ch|sh|[a-z]")
LETTER = re.compile("[a-z]")


def neighbors(types, unit=GLYPH):
    """Types at glyph edit distance exactly 1."""
    units = {w: tuple(unit.findall(w)) for w in types}
    by_units = {u: w for w, u in units.items()}
    out = {w: set() for w in types}
    slots = {}
    for w, u in units.items():
        for i in range(len(u)):
            rest = u[:i] + u[i + 1:]
            slots.setdefault((i, rest), []).append(w)
            if rest in by_units:
                out[w].add(by_units[rest])
                out[by_units[rest]].add(w)
    for group in slots.values():
        for w in group:
            out[w].update(x for x in group if x != w)
    return out


def distances(tokens, near):
    last, found = {}, []
    for i, w in enumerate(tokens):
        seen = [last[n] for n in near[w] if n in last]
        found.append(i - max(seen) if seen else None)
        last[w] = i
    return found


# reviewed code's convention, adopted after the blind pass
BASE = dict(braces="deleted", loci="paragraph", units="letters", lookback="page",
            apostrophe="drop", tilde="join",
            comma="split", reading="first")


def load_reviewed(path, o):
    lang, pages = {}, {}
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            lang[head[1]] = head[2]
            continue
        kind = r"[@+*=~&]?P\w?" if o["loci"] == "paragraph" else r"[^>]*"
        m = re.match(r"<(f\d+[rv]\d?)\.\d+," + kind + r">\s*(.*)", raw)
        if not m or m[1] not in lang:
            continue
        pick = r"\[([^:\]]*)(:[^\]]*)?\]" if o["reading"] == "first" else r"\[(?:[^\]]*:)?([^:\]]*)\]"
        t = re.sub(pick, r"\1", m[2]).replace("<->", ".")
        if o["tilde"] == "split":
            t = t.replace("<~>", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", r"\1" if o["braces"] == "kept" else "", t).replace(",", "." if o["comma"] == "split" else "")
        if o["apostrophe"] == "strip":
            t = t.replace("'", "")
        words = [w for w in t.split(".") if re.fullmatch("[a-z]+", w)]
        if words:
            pages.setdefault(lang[m[1]], {}).setdefault(m[1], []).extend(words)
    return {k: list(v.values()) for k, v in pages.items()}


def measure(pages, near, lookback):
    """Share in percent, median distance, tokens, tokens with a relative."""
    streams = pages if lookback == "page" else [[w for p in pages for w in p]]
    d = [x for s in streams for x in distances(s, near)]
    have = [x for x in d if x is not None]
    return 100 * sum(x <= 10 for x in have) / len(d), statistics.median(have), len(d), len(have)


def draws(pages, near, lookback, rngs):
    out = [measure([r.sample(p, len(p)) for p in pages], near, lookback) for r in rngs]
    return [x[0] for x in out], [x[1] for x in out]


def run(path, o):
    pages = load_reviewed(path, o)
    result = {}
    for lang in "AB":
        near = neighbors({w for p in pages[lang] for w in p},
                         GLYPH if o["units"] == "glyphs" else LETTER)
        share, median, n, have = measure(pages[lang], near, o["lookback"])
        rng = random.Random(1412)
        sh, med = draws(pages[lang], near, o["lookback"], [rng] * 5)
        replay, _ = draws(pages[lang], near, o["lookback"], [random.Random(s) for s in range(5)])
        result[lang] = dict(pages=len(pages[lang]), tokens=n, have=have, share=share,
                            median=median, shuffled=statistics.mean(sh), sd=statistics.stdev(sh),
                            shuffled_median=statistics.mean(med), replay=statistics.mean(replay))
    return result


def describe(name, r):
    return "".join(
        f"{name} {l} pages={v['pages']} tokens={v['tokens']} with_relative={v['have']} "
        f"median={v['median']} shuffled_median={v['shuffled_median']:.1f} share={v['share']:.4f} "
        f"shuffled={v['shuffled']:.4f} sd={v['sd']:.4f} excess={v['share'] - v['shuffled']:+.4f} "
        f"replay_shuffled={v['replay']:.4f} replay_excess={v['share'] - v['replay']:+.4f}\n"
        for l, v in r.items())


def check_rows(name, r, deciding):
    rows = []
    target = {"A": (23.1, 20.7, 2.4, 3), "B": (23.6, 20.8, 2.8, 4)}
    for l, v in r.items():
        share, shuf, excess, line = target[l]
        source = f"results/t054.md:{line} findings.csv:49"
        tol = 4 * v["sd"] * (2 / 5) ** 0.5 + 0.05
        got = v["share"] - v["shuffled"]
        for row, want, have, t, ok in (
                ("share", share, v["share"], "prints equal", f"{v['share']:.1f}" == f"{share:.1f}"),
                ("shuffled", shuf, v["shuffled"], f"{tol:.3f}", abs(v["shuffled"] - shuf) <= tol),
                ("excess", excess, got, f"{tol:.3f}", abs(got - excess) <= tol)):
            rows.append((f"{name} {l} {row}", want, f"{have:.4f}", t, deciding, yes(ok), source))
        for row, want, ok in (("excess at least half Timm", 2.1, got >= 2.1),
                              ("excess above every language", 0.5, got > 0.5)):
            rows.append((f"{name} {l} {row}", want, f"{got:.4f}", "call", deciding, yes(ok),
                         "results/t054.md:11" if l == "A" else "results/t054.md:12"))
        replay = v["replay"]
        rows.append((f"{name} {l} shuffled with seeds 0-4", shuf, f"{replay:.4f}", "prints equal",
                     "no", yes(f"{replay:.1f}" == f"{shuf:.1f}"), source))
        rows.append((f"{name} {l} excess with seeds 0-4", excess, f"{v['share'] - replay:.4f}",
                     "prints equal", "no", yes(f"{v['share'] - replay:.1f}" == f"{excess:.1f}"), source))
        rows.append((f"{name} {l} median", "none printed", v["median"], "none", "no", "not scored",
                     "tasks.csv:55"))
    return rows


def yes(ok):
    return "yes" if ok else "no"


def main():
    path, out = sys.argv[1], Path(sys.argv[2])
    logged = run(path, BASE)
    committed = run(path, BASE | {"braces": "kept"})
    text = describe("logged-loader", logged) + describe("committed-loader", committed)
    rows = check_rows("logged loader", logged, "yes") + check_rows("committed loader", committed, "no")
    for key, value in (("units", "glyphs"), ("loci", "all"), ("lookback", "stream"),
                       ("apostrophe", "strip"), ("tilde", "split"),
                       ("comma", "join"), ("reading", "last")):
        r = run(path, BASE | {key: value})
        text += describe(f"{key}={value}", r)
        rows += check_rows(f"{key}={value}", r, "no")
    (out / "recount.txt").write_text(text)
    (out / "checks.csv").write_text("name,T054,recount,tolerance,deciding,pass,source\n" + "".join(
        ",".join(map(str, r)) + "\n" for r in rows))
    print(text, end="")
    print("deciding failures:", [r[0] for r in rows if r[4] == "yes" and r[5] == "no"])


if __name__ == "__main__":
    main()
