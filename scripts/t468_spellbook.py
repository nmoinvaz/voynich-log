"""T468: is the plaintext a Latin book of conjurations? Rule and controls in results/t468/plan.md.

Usage: t468_spellbook.py REPO BIBLES WORK DL OUTDIR [explore]"""
import collections, json, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
import scorecard as SC  # noqa: E402
import gates as G  # noqa: E402
import t448_abbreviated_latin as H  # noqa: E402
import t456_gates as GT  # noqa: E402
import repeat_screen as rs  # noqa: E402

MAGIC = ["Grimoire", "Notoria", "Heptameron", "Agrippa", "Exorcism OCR"]
LONG = 200000  # as T448: only long texts start later in layout B


def clean(dl, name):
    return (dl / f"t468_{name.split()[0].lower()}" / "clean.txt").read_text().split()


def flat(T): return [ln for pg in T for para in pg for ln in para]


def versions(ws):
    return {"plain": [tuple(w) for w in ws], "heavy": [H.abbreviate(w, True) for w in ws]}


def pour(s, V):
    off = 30000 if V[0] == "B" and len(s) > LONG else 0
    T = V[1]
    return SC.wrap_into(s[off:], SC.skeleton(T), SC.mean_len(s[:20000]) / SC.mean_len(SC.words(T)))


def junction(lines, reps=200, seed=468):
    """z of the edge MI and same-symbol observed/expected, against word order shuffled inside each line."""
    rnd = random.Random(seed)
    def stats(ls):
        p = [(a[-1], b[0]) for ln in ls for a, b in zip(ln, ln[1:])]
        return G._mi(p), sum(a == b for a, b in p)
    mi, same = stats(lines)
    null = [stats([rnd.sample(ln, len(ln)) for ln in lines]) for _ in range(reps)]
    m = [x for x, _ in null]; s = statistics.mean(y for _, y in null)
    return (mi - statistics.mean(m)) / statistics.pstdev(m), same / s if s else float("nan")


def write(path, lines):
    path.write_text("".join(json.dumps([list(w) for w in ln]) + "\n" for ln in lines))


def score(texts, V, out):
    """texts: {name: word list}. Returns {layout: {(name, version): traits + extras}}."""
    res = {}
    for L in "AB":
        t = H.measures(V[L], H.SEED); vlines = flat(V[L])
        res[L] = {("Voynich", "eva"): t}
        ref = GT.Reference([ln for ln in vlines])
        t["jz"], t["same"] = junction(vlines)
        for name, ws in texts.items():
            for ver, s in versions(ws).items():
                T = pour(s, (L, V[L])); lines = flat(T)
                r = H.measures(T, H.SEED)
                r["tokens"] = sum(map(len, lines))
                n = min(r["tokens"], GT.tokens(vlines))
                (r["gedge"], r["gsing"]), (r["vedge"], r["vsing"]) = GT.measure(lines, n), ref.at(n)
                r["gates"] = [GT.gate(r["gedge"], r["vedge"]), GT.gate(r["gsing"], r["vsing"])]
                r["h2"] = G.h2(G.first(lines, n)); r["vh2"] = G.h2([[list("".join(w)) for w in ln] for ln in G.first(vlines, n)])
                r["jz"], r["same"] = junction(lines)
                r["missed"] = H.misses(r, t)
                res[L][(name, ver)] = r
                if out and name in MAGIC:
                    write(out / f"{name.split()[0].lower()}_{ver}_{L}.lines.jsonl", lines)
                print(L, name, ver, r["tokens"], len(r["missed"]), r["missed"], file=sys.stderr, flush=True)
    return res


def counting(res, name):
    """The version with fewer misses in layout A, tie to heavy."""
    return min(("heavy", "plain"), key=lambda v: len(res["A"][(name, v)]["missed"]))


def cell(k, r, t):
    return H.fmt(k, r[k]) + (" ✓" if SC.match(k, r[k], t[k]) else " ✗")


def trait_table(res, L, cols):
    t = res[L][("Voynich", "eva")]
    out = [f"### Layout {L} (✓ = within the band around Voynich {L})", "",
           "| Trait | Voynich | " + " | ".join(f"{n} {v}" for n, v in cols) + " |", "|---|" + "---:|" * (len(cols) + 1)]
    for k in H.KEYS:
        out.append(f"| {SC.LABEL[k]} | {H.fmt(k, t[k])} | " + " | ".join(cell(k, res[L][c], t) for c in cols) + " |")
    out.append("| Traits missed (of 12) | - | " + " | ".join(str(len(res[L][c]["missed"])) for c in cols) + " |")
    out.append("| Word tokens in the layout | - | " + " | ".join(f"{res[L][c]['tokens']:,}" for c in cols) + " |")
    return out + [""]


def lag_table(texts):
    out = ["### Word repeats at lag 1 and 2 (observed / shuffled, 300-word pages)", "",
           "| Text | Version | Lag 1 | Lag 2 |", "|---|---|---:|---:|"]
    for L, u in rs.voynich_by_language().items():
        a, b = rs.ratios(u); out.append(f"| Voynich {L} | eva | {a:.2f} | {b:.2f} |")
    for name, ws in texts.items():
        for ver, s in versions(ws).items():
            a, b = rs.ratios(s[:rs.LIMIT]); out.append(f"| {name} | {ver} | {a:.2f} | {b:.2f} |")
    return out + [""]


def gate_table(res, cols):
    out = ["### Gates, h2 and junction", "", "| Layout | Text | Edge MI (Voynich) | Singletons (Voynich) | Edge gate | Singleton gate "
           "| h2 (Voynich EVA) | Junction z | Same-glyph O/E |", "|---|---|---:|---:|---|---|---:|---:|---:|"]
    for L in "AB":
        v = res[L][("Voynich", "eva")]
        out.append(f"| {L} | Voynich | - | - | - | - | - | {v['jz']:.1f} | {v['same']:.2f} |")
        for c in cols:
            r = res[L][c]; a, b = ("pass" if x else "fail" for x in r["gates"])
            out.append(f"| {L} | {c[0]} {c[1]} | {r['gedge']:.3f} ({r['vedge']:.3f}) | {r['gsing']:.3f} ({r['vsing']:.3f}) | {a} | {b} "
                       f"| {r['h2']:.2f} ({r['vh2']:.2f}) | {r['jz']:.1f} | {r['same']:.2f} |")
    return out + [""]


def dump(res):
    return {L: {f"{n}|{v}": r for (n, v), r in d.items()} for L, d in res.items()}


def main(dl, bibles_dir, outdir, repo):
    texts = {n: clean(dl, n) for n in MAGIC}
    texts["Pliny"] = H.pliny(dl)
    texts["Pliny cut"] = texts["Pliny"][:len(texts["Grimoire"])]
    texts["Bible"] = [w for w in map(H.norm, vx.bible("Latin")) if w]
    V = {L: SC.structure(L) for L in "AB"}
    res = score(texts, V, outdir)
    tm = [tuple(vx.glyphs(w)) for w in vx.timm()]
    for L in "AB":
        t = res[L][("Voynich", "eva")]
        T = pour(tm, (L, V[L])); r = H.measures(T, H.SEED); r.update(missed=H.misses(r, t), tokens=len(SC.words(T)))
        res[L][("Timm", "eva")] = r
    cv = {n: counting(res, n) for n in texts}
    miss = lambda L, n: len(res[L][(n, cv[n])]["missed"])
    want = {"A": {"plain": 9, "heavy": 8}, "B": {"plain": 10, "heavy": 8}}
    c1 = all(len(res[L][("Pliny", v)]["missed"]) == k for L, d in want.items() for v, k in d.items())
    agree = {L: [k for k in H.KEYS if SC.match(k, res[L][("Heptameron", cv["Heptameron"])][k], res[L][("Notoria", cv["Notoria"])][k])]
             for L in "AB"}
    c2 = all(len(a) >= 9 for a in agree.values())
    margin = lambda n: all(miss(L, n) <= miss(L, "Pliny") - 2 for L in "AB")
    if not c1: verdict = "control-failed"
    elif margin("Grimoire") and c2: verdict = "supported"
    elif all(miss(L, "Grimoire") >= miss(L, "Pliny") for L in "AB") and not any(map(margin, ("Agrippa", "Notoria", "Heptameron"))):
        verdict = "refuted"
    else: verdict = "undecided"
    mech = all(res[L][("Grimoire", cv["Grimoire"])][k] > res[L][("Pliny", cv["Pliny"])][k] for L in "AB" for k in ("near", "oneedit"))
    lines = ["## T468: a Latin book of conjurations as the plaintext", "", "### Controls", "",
             "- Pliny reproduces T448 (A plain 9, heavy 8; B plain 10, heavy 8): " + ("pass" if c1 else "FAIL") + " — got " +
             "; ".join(f"{L} plain {len(res[L][('Pliny', 'plain')]['missed'])}, heavy {len(res[L][('Pliny', 'heavy')]['missed'])}" for L in "AB"),
             "- Notoria and Heptameron agree on at least 9 of 12 traits in both layouts: " + ("pass" if c2 else "FAIL") + " — " +
             ", ".join(f"{L} {len(a)}/12" for L, a in agree.items()), "",
             "### Traits missed", "", "| Text | Counting version | A plain | A heavy | B plain | B heavy | Counted A / B |",
             "|---|---|---:|---:|---:|---:|---|"]
    for n in texts:
        lines.append(f"| {n} | {cv[n]} | " + " | ".join(str(len(res[L][(n, v)]["missed"])) for L in "AB" for v in ("plain", "heavy"))
                     + f" | {miss('A', n)} / {miss('B', n)} |")
    lines += [f"| Timm | - | - | - | - | - | {len(res['A'][('Timm', 'eva')]['missed'])} / {len(res['B'][('Timm', 'eva')]['missed'])} |", "",
              f"**Verdict: {verdict}**", "",
              f"Grimoire beats Pliny on both near-repeats and one-edit neighbors, in both layouts: {'yes' if mech else 'no'}", ""]
    cols = [(n, cv[n]) for n in ("Grimoire", "Notoria", "Heptameron", "Agrippa", "Exorcism OCR", "Pliny", "Pliny cut", "Bible")]
    for L in "AB": lines += trait_table(res, L, cols + [("Timm", "eva")])
    lines += gate_table(res, cols) + lag_table(texts)
    (outdir / "t468.md").write_text("\n".join(lines) + "\n")
    (outdir / "t468.json").write_text(json.dumps({"verdict": verdict, "counting": cv, "res": dump(res)}, indent=1))
    print("\n".join(lines))


def litanies(ws, lex, size=20):
    """Words of every stretch where at least half of a 20-word window is unknown to the Bible and Pliny."""
    bad = [w not in lex for w in ws]; keep = [False] * len(ws)
    for i in range(len(ws) - size + 1):
        if sum(bad[i:i + size]) >= size / 2: keep[i:i + size] = [True] * size
    return [w for w, k in zip(ws, keep) if k]


def explore(dl, outdir):
    lex = set(H.pliny(dl)) | set(map(H.norm, vx.bible("Latin")))
    lit = {n: litanies(clean(dl, n), lex) for n in ("Grimoire", "Agrippa")}
    texts = {f"{n} litanies": w for n, w in lit.items() if len(w) >= 1000}
    V = {L: SC.structure(L) for L in "AB"}
    res = score(texts, V, None)
    for n in texts:
        for L in "AB":
            for ver, s in versions(texts[n]).items():
                write(outdir / f"{n.split()[0].lower()}_litanies_{ver}_{L}.lines.jsonl", flat(pour(s, (L, V[L]))))
    cols = [(n, v) for n in texts for v in ("plain", "heavy")]
    lines = ["## T468 exploratory: litany and name-list passages alone", "",
             "Chosen after the verdict; the pick rule is in plan.md.", "",
             "| Text | Words | Share of the text |", "|---|---:|---:|"]
    lines += [f"| {n} | {len(w):,} | {len(w) / len(clean(dl, n)):.1%} |" for n, w in lit.items()] + [""]
    for L in "AB": lines += trait_table(res, L, cols)
    lines += gate_table(res, cols) + lag_table(texts)
    (outdir / "explore.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); dl, out = Path(sys.argv[4]), Path(sys.argv[5])
    if sys.argv[6:] == ["explore"]: explore(dl, out)
    else: main(dl, sys.argv[2], out, Path(sys.argv[1]))
