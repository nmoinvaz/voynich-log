"""T594: do the parts of joined one-offs stand side by side elsewhere? Plan: results/t594/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t594_dropped_spaces.py REPO BIBLES WORK DL OUTDIR SLOTDL controls|measure"""
import json, os, random, sys
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t588_section_habits as H  # noqa: E402
from t252_joins import joins  # noqa: E402

RES = HERE.parent / "results"
SETS = {"T581": range(910, 915), "T590": range(950, 955)}
SHUFFLES, DRAWS, SIZE = 200, 20, 4000


def split_oneoffs(lines):
    """One-off type -> its cuts into two types each counted 5 or more times."""
    c = Counter(w for ln in lines for w in ln)
    common = {w for w, n in c.items() if n >= 5}
    out = {}
    for w, n in c.items():
        if n == 1:
            cuts = [(w[:i], w[i:]) for i in range(1, len(w)) if w[:i] in common and w[i:] in common]
            if cuts: out[w] = cuts
    return out


def adjacency(lines, splits, only=None):
    """Counts of split one-offs with a cut adjacent in order and reversed, observed and mean over shuffles."""
    words = list(only if only is not None else splits)
    fwd, rev = {}, {}
    for k, w in enumerate(words):
        for a, b in splits[w]:
            fwd.setdefault((a, b), set()).add(k)
            rev.setdefault((b, a), set()).add(k)

    def count(ls):
        got = {p for ln in ls for p in zip(ln, ln[1:])}
        return [len(set().union(*(d[p] for p in got if p in d))) for d in (fwd, rev)]

    obs, total, rnd = count(lines), [0, 0], random.Random(594)
    for _ in range(SHUFFLES):
        got = count([rnd.sample(ln, len(ln)) for ln in lines])
        total = [t + g for t, g in zip(total, got)]
    return {"n": len(words), "multi": sum(len(splits[w]) > 1 for w in words), "obs": obs, "exp": [t / SHUFFLES for t in total]}


def lengths(splits):
    mix = Counter()
    for cuts in splits.values():
        for a, b in cuts: mix[f"{len(a)}|{len(b)}"] += 1 / len(cuts)
    return mix


def measure(lines):
    s = split_oneoffs(lines)
    return {**adjacency(lines, s), "words": sum(map(len, lines)), "lengths": lengths(s)}


def draws(pages, seed):
    """t592's random-page draws cut at 4,000 words; yields each draw's lines."""
    rnd = random.Random(seed)
    for _ in range(DRAWS):
        order = list(range(len(pages)))
        rnd.shuffle(order)
        lines, n = [], 0
        for i in order:
            lines += pages[i]
            n += sum(map(len, pages[i]))
            if n >= SIZE: break
        assert n >= SIZE
        yield lines


def load(out):
    """Text name -> pages -> lines -> words (tuples)."""
    H.R.setup(out)
    V = H.V
    texts = {f"Voynich {L}": V.U.V[L] for L in "AB"}
    for t, seeds in SETS.items():
        for L in "AB":
            for s in seeds:
                texts[f"{t} {L} {s}"] = H.rebuild(RES / t.lower() / f"{L}_seed{s}")
                assert len(texts[f"{t} {L} {s}"]) == len(V.U.V[L])
    return {n: [[[tuple(w) for w in ln] for para in pg for ln in para] for pg in T] for n, T in texts.items()}


def flat(pages): return [ln for p in pages for ln in p]


def plant(lines):
    c = Counter(w for ln in lines for w in ln)
    spots = [(i, j) for i, ln in enumerate(lines) for j in range(len(ln) - 1) if c[ln[j]] >= 5 and c[ln[j + 1]] >= 5]
    want, used, at, made = round(.02 * len(spots)), set(), {}, []
    for i, j in random.Random(5940).sample(spots, len(spots)):
        if len(at) == want: break
        if (i, j) in used or (i, j + 1) in used: continue
        used |= {(i, j), (i, j + 1)}
        at[i, j] = lines[i][j] + lines[i][j + 1]
        made.append(at[i, j])
    out = []
    for i, ln in enumerate(lines):
        new, j = [], 0
        while j < len(ln):
            if (i, j) in at: new.append(at[i, j]); j += 2
            else: new.append(ln[j]); j += 1
        out.append(new)
    assert len(at) == want
    return out, len(spots), made


def controls(out, pages):
    was = json.loads((RES / "t592/t592.json").read_text())["texts"]
    md, bad, rows = ["## T594 controls", ""], [], []
    for n, p in pages.items():
        here = []
        for lines in [flat(p), *draws(p, 592)]:
            ws = [w for ln in lines for w in ln]
            hap, share, _ = joins(ws)
            got = len(split_oneoffs(lines))
            assert got == round(share * hap)
            here.append(got)
        then = [was[n]["page"]["whole"]["splits"], *(d["4000"]["splits"] for d in was[n]["random"])]
        if here != then: bad.append(n)
        rows.append(f"| {n} | {then[0]:,} | {here[0]:,} | {sum(then[1:]):,} | {sum(here[1:]):,} |")
        print(n, here[0], here == then, flush=True)
    md += [f"1. Split one-off counts against T592's, {len(pages)} texts, whole size and {DRAWS} draws of {SIZE:,} words: "
           f"{'all equal (pass)' if not bad else 'FAIL: ' + ', '.join(bad)}.", "",
           "| Text | Whole, T592 | Whole, here | 4,000 summed, T592 | 4,000 summed, here |", "|---|---:|---:|---:|---:|", *rows, ""]
    lines, spots, made = plant(flat(pages["Voynich B"]))
    s = split_oneoffs(lines)
    x = adjacency(lines, s)
    mine = [w for w in set(made) if w in s]
    d = adjacency(lines, s, mine)
    oe, mine_oe = [o / e for o, e in zip(x["obs"], x["exp"])], [o / e for o, e in zip(d["obs"], d["exp"])]
    ok = oe[0] >= 2
    md += [f"2. Planted text: {len(made):,} of {spots:,} common pairs in Voynich B joined. Split one-offs {x['n']:,}. In order "
           f"{x['obs'][0]:,} observed, {x['exp'][0]:.1f} expected, O/E {oe[0]:.2f}; reversed {x['obs'][1]:,}, {x['exp'][1]:.1f}, "
           f"O/E {oe[1]:.2f}. Need in-order O/E >= 2: {'pass' if ok else 'FAIL'}.",
           f"   Diagnostic, the {d['n']:,} split one-offs made by the planted joins alone: in order {d['obs'][0]:,} of {d['n']:,}, "
           f"expected {d['exp'][0]:.1f}, O/E {mine_oe[0]:.2f}; reversed {d['obs'][1]:,}, {d['exp'][1]:.1f}, O/E {mine_oe[1]:.2f}."]
    (out / "controls.md").write_text("\n".join(md) + "\n")
    res = {"pass": not bad and ok, "counts_equal": not bad, "planted": {**x, "joins": len(made), "spots": spots, "oe": oe},
           "planted_only": {**d, "oe": mine_oe}}
    (out / "controls.json").write_text(json.dumps(res, indent=1) + "\n")
    print("\n".join(md[-2:]))
    if not res["pass"]:
        (out / "t594.json").write_text(json.dumps({"verdict": "control-failed", "controls": res}, indent=1) + "\n")
        print("control-failed")


def pool(xs):
    """Sum counts over samples; shares and O/E come from the sums."""
    n, multi = sum(x["n"] for x in xs), sum(x["multi"] for x in xs)
    obs, exp = [sum(x["obs"][i] for x in xs) for i in (0, 1)], [sum(x["exp"][i] for x in xs) for i in (0, 1)]
    mix = Counter()
    for x in xs: mix.update(x["lengths"])
    return {"samples": len(xs), "words": sum(x["words"] for x in xs) / len(xs), "splits": n / len(xs), "multi": multi / n,
            "obs": [o / n for o in obs], "exp": [e / n for e in exp], "oe": [o / e if e else None for o, e in zip(obs, exp)],
            "range": [[min(v), max(v)] for v in ([x["obs"][i] / x["exp"][i] for x in xs if x["exp"][i]] for i in (0, 1))],
            "lengths": {k: v / n for k, v in sorted(mix.items())}}


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out = Path(sys.argv[5]).resolve(); stage = sys.argv[7]
    pages = load(out)
    if stage == "controls": controls(out, pages)
    elif stage == "measure":
        assert json.loads((out / "controls.json").read_text())["pass"]
        raw = {}
        for n, p in pages.items():
            raw[n] = {"whole": [measure(flat(p))], "4000": [measure(x) for x in draws(p, 594)]}
            print(n, flush=True)
        groups = {f"Voynich {L}": [f"Voynich {L}"] for L in "AB"}
        for t, seeds in SETS.items():
            for L in "AB": groups[f"{t} {L}"] = [f"{t} {L} {s}" for s in seeds]
        res = {g: {k: pool([x for n in ns for x in raw[n][k]]) for k in ("whole", "4000")} for g, ns in groups.items()}
        v = [res[f"Voynich {L}"]["whole"]["oe"] for L in "AB"]
        verdict = ("favored" if all(f >= 2 and r < 1.5 for f, r in v) else "refuted" if all(f < 1.3 for f, _ in v)
                   else "undecided")
        (out / "t594.json").write_text(json.dumps({"verdict": verdict, "sets": res, "texts": raw}, indent=1) + "\n")
        for g, c in res.items():
            for k, x in c.items():
                print(f"{g:10} {k:5} n {x['splits']:7.1f} multi {x['multi']:.1%} obs {x['obs'][0]:.3f} {x['obs'][1]:.3f} "
                      f"exp {x['exp'][0]:.3f} {x['exp'][1]:.3f} oe {x['oe'][0]:.2f} {x['oe'][1]:.2f}")
        print("verdict:", verdict)
