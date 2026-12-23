"""T1123: compare the replay with results/t452. Writes files.csv, texts.sha256, differences.csv and quoted.md.
Usage: t1123_compare.py, from anywhere."""
import csv, hashlib, json, math, sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
old, out = root / "results/t452", root / "results/t1123"
new = out / "replay"
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

with open(out / "files.csv", "w") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["file", "bytes_old", "bytes_new", "result"])
    for p in sorted(old.iterdir()):
        q = new / p.name
        w.writerow([p.name, p.stat().st_size, q.stat().st_size if q.exists() else "",
                    "not written by a script" if not q.exists() else "identical" if sha(p) == sha(q) else "differs"])

big = sorted(q for q in new.iterdir() if q.name != "texts.sha256" and q.stat().st_size > 100_000)
(new / "texts.sha256").write_text("".join(f"{sha(q)}  results/t1123/replay/{q.name}\n" for q in big))


def leaves(x, path=()):
    if isinstance(x, dict):
        for k, v in x.items(): yield from leaves(v, path + (str(k),))
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from leaves(v, path + (str(i),))
    else: yield "/".join(path), x


def kind(a, b):
    if a == b and type(a) is type(b): return "exact"
    if isinstance(a, float) and isinstance(b, float) and math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-15): return "last digits"
    return "moved"


counts, differ = {}, []
for p in sorted(old.glob("*.json")):
    a, b = dict(leaves(json.loads(p.read_text()))), dict(leaves(json.loads((new / p.name).read_text())))
    c = counts[p.name] = {"exact": 0, "last digits": 0, "moved": 0}
    for k in sorted(set(a) | set(b)):
        r = kind(a[k], b[k]) if k in a and k in b else "moved"
        c[r] += 1; row = [p.name, k, a.get(k, "missing"), b.get(k, "missing"), r]
        if r != "exact": differ.append(row)
with open(out / "differences.csv", "w") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["file", "path", "old", "new", "result"]); w.writerows(differ)
print(f"{'file':28} {'exact':>7} {'last':>5} {'moved':>6}")
for n, c in counts.items(): print(f"{n:28} {c['exact']:7} {c['last digits']:5} {c['moved']:6}")

# Numbers quoted in REPORT.md and F548, recomputed from the replay
sys.argv = ["x", str(Path.home() / "Source/voynich-research"), str(Path.home() / "Source/voynich-log/dl/bible"), "/tmp",
            str(Path.home() / "Source/voynich-log/dl")]
sys.path.insert(0, str(root / "scripts"))
import mx  # noqa: E402
mx.setup(sys.argv[1], sys.argv[4])
import t452_mix as M, t452_score as S  # noqa: E402

R = {s: S.run(new, s) for s in (452, 453, 454)}
P = R[452]; D = P["D"]; V = D["Voynich"]
rows = []
def q(what, quoted, got): rows.append((what, quoted, got, "yes" if quoted == got else "NO"))
def num(v, n=3): return f"{v:.{n}f}".lstrip("0")
def signed(v): return ("+" if v > 0 else "-") + num(abs(v))

toks, spans, content = M.load(sys.argv[2])
con = [i for i, t in enumerate(toks) if t not in M.LATIN_FUNC]
q("Latin words in stream", "60,010", f"{len(toks):,}")
q("verses in stream", "3672", str(len(spans)))
q("Latin function list, words (REPORT)", "190", str(len(M.LATIN_FUNC)))
q("Latin function tokens", "23,245", f"{len(toks) - len(con):,}")
for v, share, empty, real in (("Italian", "99.6%", "14", ".248/.496/.745"), ("German", "100.0%", "0", ".248/.498/.748")):
    _, r, e = M.mix(toks, spans, content, v, 1.0)
    q(f"{v} f=1 content tokens replaced", share, f"{sum(r[i] for i in con) / len(con):.1%}")
    q(f"{v} verses with no content word", empty, str(e))
    q(f"{v} realized shares .25/.5/.75", real, "/".join(num(sum(M.mix(toks, spans, content, v, f)[1]) / len(con)) for f in (.25, .5, .75)))
for k, a, b in (("edge", "+.119", "+.225"), ("R", ".08", ".14"), ("halves", "+.189", "+.259"), ("wordmi", "+.060", "+.082"),
                ("Rlast", ".491", ".615"), ("types", "2,966", "2,307")):
    fm = (lambda v: f"{v:,.0f}") if k == "types" else (lambda v: num(v, 2)) if k == "R" else (lambda v: num(v)) if k == "Rlast" else signed
    q(f"Voynich {k} A / B", f"{a} / {b}", f"{fm(V['A'][k])} / {fm(V['B'][k])}")
q("target traits in rank order", "edge R halves wordmi Rlast types", " ".join(r[0] for r in P["top"]))
q("Voynich A-B glyph-bigram JSD, bits", ".094", num(P["vj"]))
bs = {(x, y): h for x, y, h, _ in P["bs"]}
q("Bible (A) vs Pliny (B)", "0", str(len(bs["Latin", "Pliny"])))
q("Pliny (A) vs Bible (B)", "4", str(len(bs["Pliny", "Latin"])))
q("traits of Pliny (A) vs Bible (B)", "halves wordmi Rlast types", " ".join(bs["Pliny", "Latin"]))
q("mix pairs tried", "48", str(len(P["sc"])))
q("best mix pair", "4", str(P["best_mix"]))
for s, n in ((452, "3"), (453, "4"), (454, "3")): q(f"seed {s}: pairs scoring 4", n, str(R[s]["n4"]))
for s in (452, 453, 454): q(f"seed {s}: verdict", "refuted", R[s]["verdict"])
name = lambda s: s.replace("_0.", " .").replace("_", " ")
four = {s: sorted(f"{name(x)} -> {name(y)}" for x, y, h, _ in R[s]["sc"] if len(h) >= 4) for s in R}
q("seed 452: pairs scoring 4", "German .5 -> German 1; German .75 -> German 1; Italian .75 -> Italian 1", "; ".join(four[452]))
q("seed 453: pair added", "German .25 -> German 1", "; ".join(sorted(set(four[453]) - set(four[452]))))
q("traits of every seed-452 4-pair", "halves wordmi Rlast types", " / ".join(sorted({" ".join(h) for _, _, h, _ in P["sc"] if len(h) >= 4})))
j4 = [j for _, _, h, j in P["sc"] if len(h) >= 4]
q("JSD range of the 4-pairs", ".025-.054", f"{num(min(j4))}-{num(max(j4))}")
q("Timm, one text in both layouts", "0", str(len(P["timm"][2])))
q("best same-text pair", "2", str(max(len(h) for _, _, h, _ in P["same"])))
q("mix pairs with JSD within 25% of Voynich / best", "9 / 3", f"{P['jsd_band_n']} / {P['jsd_band_best']}")
q("specific to mixing", "True", str(P["specific"]))
q("types per 10k, B layout: German 1 / Italian 1 / Latin", "1,926 / 2,129 / 3,068",
  " / ".join(f"{D[n]['B']['types']:,.0f}" for n in ("German_1", "Italian_1", "Latin")))
texts = [n for n in D if n not in ("Voynich", "Voynich_bg")]
same_text = [f"{n} {k} (seed {s})" for s in R for n in texts for k in ("edge", "R") if R[s]["D"][n]["B"][k] >= R[s]["D"][n]["A"][k]]
q("one text in both layouts: cases with edge or R not smaller in B", "0", str(len(same_text)))
cross = [f"{name(x)} -> {name(y)} {k} (seed {s})" for s in R for x, y, h, _ in R[s]["sc"] for k in ("edge", "R") if k in h]
q("mix pairs reproducing edge or R (F548: none makes B larger)", "0", str(len(cross)))
(out / "quoted.md").write_text("| Quantity | T452 quotes | Replay | Same |\n|---|---|---|---|\n" + "".join(f"| {' | '.join(r)} |\n" for r in rows)
                               + "\nMix pairs that reproduce edge or R: " + ("; ".join(cross) or "none") + "\n")
print((out / "quoted.md").read_text())
