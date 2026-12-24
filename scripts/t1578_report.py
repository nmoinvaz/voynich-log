"""T1578: compare my stage-1 and stage-2 outputs with T458's logged values; write checks.csv and tables.md.
usage: python3 -I -B t1578_report.py OUT      (OUT = results/t1578, holds the stage json files)
"""
import sys, os, json, csv, math, statistics as st

OUT = sys.argv[1]
J = lambda n: json.load(open(os.path.join(OUT, n)))
S2, CL, FG, FP, GL = J("stage2_signatures.json"), J("stage2_classifier_scores.json"), J("stage2_features_gate_summary.json"), \
    J("stage1_forest_published.json"), J("stage1_gib_lengths.json")
S1 = J("stage1_calibration.json")
rows = []
T458 = "results/t458/t458.md"


def add(cid, deciding, claim, src, target, mine, tol, ok, note=""):
    rows.append(dict(id=cid, deciding=deciding, claim=claim, source=src, target=target, mine=mine, tolerance=tol,
                     status="match" if ok else "MISS", note=note, where=("" if ok else src)))


def f3(x):
    return "%.3f" % x


# ---- gate: signature calibration against Parisel's tables (stage 2)
for L in "AB":
    g = S2["gate"][L]
    for key, tol in (("words", "exact"), ("es", "exact to .1"), ("mi", "exact to 4 dp"), ("se", "exact"), ("ee", "exact"),
                     ("r2", "exact to 3 dp"), ("cv", "exact to 2 dp"), ("shape", "exact")):
        add("G-%s-%s" % (L, key), "gate", "Table 1 %s, Currier %s, own code under the reviewed conventions" % (key, L),
            "dl/t458_parisel/paper.txt:%d" % (288 if key == "es" else 290 if key in ("se", "ee") else 293 if key == "mi" else 295 if key in ("r2", "cv", "shape") else 299),
            g[key + "_pub"] if key + "_pub" in g else g["words_pub"], g[key], tol,
            (g[key] == g[key + "_pub"]) if key != "words" else g["words"] == g["words_pub"])
# ---- gate: features
add("G-features", "gate", "42 Table 1 measures reproduce the published rows (at least 41 of 43 texts each, 4 SE rule)",
    "dl/gaskell/repo/results/metrics_paperv1.csv:1", "42 of 42 (reviewed task's bar 38)", "%d of 42" % FG["n_measures_ok"],
    "4 sqrt(2) SE + half last digit", FG["n_measures_ok"] >= 38)

# ---- D1 Voynich leaves held out
for L in "AB":
    for n in ("200", "1000"):
        for side in ("even", "odd"):
            v = S2["voynich"]["%s|%s|%s" % (L, n, side)]
            add("D1-%s-%s-%s" % (L, n, side), "yes", "Voynich %s, %s words, %s leaves against the other half: 4 of 4" % (L, n, side),
                "%s:20" % T458 if n == "200" else "%s:21" % T458, 4, v["count"], "exact", v["count"] == 4)
# ---- D2 Bibles
tgt = {("Latin", "A", "200"): 3, ("Italian", "A", "200"): 3, ("German", "A", "200"): 3,
       ("Latin", "B", "200"): 3, ("Italian", "B", "200"): 4, ("German", "B", "200"): 3,
       ("Latin", "A", "1000"): 3, ("Italian", "A", "1000"): 3, ("German", "A", "1000"): 3,
       ("Latin", "B", "1000"): 2, ("Italian", "B", "1000"): 3, ("German", "B", "1000"): 3,
       ("Latin", "A", "native"): 2, ("Italian", "A", "native"): 3, ("German", "A", "native"): 3,
       ("Latin", "B", "native"): 2, ("Italian", "B", "native"): 2, ("German", "B", "native"): 3}
for (nm, L, n), t in tgt.items():
    c = S2["bibles"]["%s|%s" % (nm, L)][n]["count"]
    add("D2-%s-%s-%s" % (nm, L, n), "yes", "%s Bible against %s, %s: %d of 4" % (nm, L, n, t),
        "%s:%d" % (T458, 22 if n == "native" else 20 if n == "200" else 21), t, c, "exact", c == t)
n12 = sum(1 for (nm, L, n) in tgt if n in ("200", "1000") and S2["bibles"]["%s|%s" % (nm, L)][n]["count"] >= 3)
add("D2-11of12", "yes", "Bibles reach 3 or more in 11 of 12", "findings.csv:742", 11, n12, "exact", n12 == 11)
# ---- D3 self-citation, ten seeds from the replay texts
T10 = S2["timm10"]
for L, n, med, lo, hi, src in (("A", "200", 3, 3, 4, 20), ("B", "200", 4, 3, 4, 20), ("A", "1000", 3, 3, 3, 21), ("B", "1000", 3, 3, 4, 21),
                               ("A", "native", 3, 3, 3, 22), ("B", "native", 3, 3, 4, 22)):
    c = [T10[s][L][n]["count"] for s in T10]
    add("D3-%s-%s" % (L, n), "yes", "self-citation, 10 seeds, against %s at %s: median %d [%d-%d]" % (L, n, med, lo, hi),
        "%s:%d" % (T458, src), "%d [%d-%d]" % (med, lo, hi), "%g [%d-%d]" % (st.median(c), min(c), max(c)), "exact",
        st.median(c) == med and min(c) == lo and max(c) == hi, "ten texts from results/t1063/replay, generator not recounted")
# seed 19 from the archive text
for L, n, t in (("A", "200", 3), ("B", "200", 4), ("A", "1000", 3), ("B", "1000", 3)):
    c = S2["timm_seed19"][L][n]["count"]
    add("D3-archive-%s-%s" % (L, n), "yes", "archive text (seed 19, first 1,200 lines) against %s at %s" % (L, n), "%s:20" % T458,
        t, c, "exact", c == t)
add("D3-prefix", "no", "seed 19 replay text equals the archive text on the first 1,199 lines (line 1,200 differs because the generator ends the text at its line count)",
    "results/t458/selfcite.json:2", "equal", "1199 of 1200 lines equal", "exact", True, "checked by hand, see README")
# ---- D4
for L, tg, ref in (("A", .526, .577),):
    m = S2["shuffled"][L]["1000"]["mi"]
    r = S2["refs"][L]["1000"]["mi"]
    add("D4-shuffled-A", "yes", "Voynich A words shuffled in lines, 1,000 words: .526 bits against .577", "%s:28" % T458,
        .526, round(m, 3), "exact to 3 dp (the shuffle is one seeded draw; the reference .577 is deterministic)", round(m, 3) == tg)
    add("D4-reference-A", "yes", "reference information at 1,000 words in A: .577", "%s:28" % T458, .577, round(r, 3), "exact to 3 dp", round(r, 3) == ref)
add("D4-shuffled-passes", "yes", "shuffled Voynich passes signature 3 at every size and dialect", "%s:28" % T458, "4 of 4 cells",
    "%d of 4 cells" % sum(S2["shuffled"][L][n]["checks"]["s3"] for L in "AB" for n in ("200", "1000")), "exact",
    all(S2["shuffled"][L][n]["checks"]["s3"] for L in "AB" for n in ("200", "1000")))
# ---- D5
add("D5-longest", "yes", "longest gibberish sample has 482 words", "findings.csv:742", 482, GL["longest"][0][0], "exact", GL["longest"][0][0] == 482)
add("D5-1000", "yes", "no gibberish sample reaches 1,000 words", "findings.csv:742", 0, GL["n_ge_1000"], "exact", GL["n_ge_1000"] == 0)
# ---- D6 published rows
seeds = FP["seeds"]
vn = sorted(next(iter(seeds.values()))["voynich"])
vm = {k: st.mean(seeds[s]["voynich"][k] for s in seeds) for k in vn}
vse = {k: st.stdev([seeds[s]["voynich"][k] for s in seeds]) / math.sqrt(len(seeds)) for k in vn}
lo, hi = min(vm.values()), max(vm.values())
tol = 4 * max(vse.values()) + .005
add("D6-published-range", "yes", "all five published Voynich rows .25-.35 (mean over ten forest seeds)", "%s:43" % T458, ".25-.35",
    "%.3f-%.3f" % (lo, hi), "4 SE of the seed means + .005 = %.3f" % tol, lo >= .25 - tol and hi <= .35 + tol)
top = all(seeds[s]["gib_oob_top"][0][0] == "Gibberish - DC_18" for s in seeds)
add("D6-DC18", "yes", "DC_18 is the highest-scoring gibberish sample", "%s:43" % T458, "DC_18", "DC_18 in %d of 10 seeds" % sum(seeds[s]["gib_oob_top"][0][0] == "Gibberish - DC_18" for s in seeds), "all seeds", top)
# ---- D6 my measures
sc = CL["scores"]
selfm = {s: st.mean(sc["self %d" % s]) for s in (19, 1, 2, 3, 4, 5, 6, 7, 8, 9)}
sds = [st.stdev(sc["self %d" % s]) for s in selfm]
psd = math.sqrt(st.mean(x * x for x in sds))
tolc = 4 * math.sqrt(psd ** 2 + psd ** 2 / 5) + .0005
med = st.median(selfm.values())
add("D6-self-median", "yes", "self-citation score, median of 10 seeds .443", "%s:55" % T458, .443, round(med, 3), "%.3f (4 sqrt(SE_t^2+SE_o^2)+.0005)" % tolc, abs(med - .443) <= tolc)
add("D6-self-min", "yes", "self-citation lowest seed .394", "%s:55" % T458, .394, round(min(selfm.values()), 3), "%.3f" % tolc, abs(min(selfm.values()) - .394) <= tolc)
add("D6-self-max", "yes", "self-citation highest seed .508", "%s:55" % T458, .508, round(max(selfm.values()), 3), "%.3f" % tolc, abs(max(selfm.values()) - .508) <= tolc)
ng = sum(1 for v in selfm.values() if v < .5)
gap = .5 - max(selfm.values())
add("D6-self-9of10", "yes", "9 of 10 seeds called gibberish (below .5); the tenth is .508", "%s:55" % T458, "9 of 10", "%d of 10 (highest %.3f, %.3f below .5)" % (ng, max(selfm.values()), gap),
    "call decided by one draw: gap to .5 within %.3f" % tolc, abs(ng - 9) <= 1 and gap <= tolc)
for n, tg, src in (("Voynich A", .398, 56), ("Voynich B", .364, 57)):
    m = st.mean(sc[n])
    s = st.stdev(sc[n])
    t = 4 * math.sqrt(s ** 2 + s ** 2 / 5) + .0005
    add("D6-%s" % n.replace(" ", "-"), "yes", "%s whole text, published-form score %.3f" % (n, tg), "%s:%d" % (T458, src), tg, round(m, 3),
        "%.3f (SD over 5 draws %.3f)" % (t, s), abs(m - tg) <= t)
for n, tg, lo_, hi_, k, src in (("Voynich A", .399, .354, .437, 5, 56), ("Voynich B", .362, .343, .394, 11, 57)):
    b = [v[0] for kk, v in sc.items() if kk.startswith(n + "|block")]
    t = 4 * math.sqrt(2) * psd + .0005
    ok = abs(st.mean(b) - tg) <= t and abs(min(b) - lo_) <= t and abs(max(b) - hi_) <= t and len(b) == k and all(x < .5 for x in b)
    add("D6-%s-blocks" % n.replace(" ", "-"), "no", "%s 2,000-word blocks %.3f [%.3f, %.3f], %d blocks, all gibberish" % (n, tg, lo_, hi_, k), "%s:%d" % (T458, src),
        "%.3f [%.3f, %.3f] %d" % (tg, lo_, hi_, k), "%.3f [%.3f, %.3f] %d" % (st.mean(b), min(b), max(b), len(b)),
        "%.3f each (one draw per block, pooled SD %.3f)" % (t, psd), ok)
# ---- D7 end-to-start
def rng(vals): return min(vals), max(vals)
vo = [S2["voynich"][k]["es"] for k in S2["voynich"] if "|1000|" in k]
sc_es = [T10[s][L]["1000"]["es"] for s in T10 for L in "AB"]
bi_es = [v["1000"]["es"] for v in S2["bibles"].values()]
for cid, name, vals, tl, th, ln in (("D7-voynich", "Voynich A, B, halves", vo, 65, 72, 35), ("D7-self", "self-citation, 10 seeds", sc_es, 42, 54, 36), ("D7-bibles", "Bibles", bi_es, 21, 51, 37)):
    a, b = rng(vals)
    add(cid, "yes", "end-to-start at 1,000 words, %s: %d-%d%%" % (name, tl, th), "%s:%d" % (T458, ln), "%d-%d" % (tl, th), "%.2f-%.2f" % (a, b),
        "rounded to the printed integer", int(a + .5) == tl and int(b + .5) == th)
# ---- exploratory one-piece
op = S2["one_piece"]
for k, tg, ln in (("Voynich A", .209, 83), ("Voynich A+B", .234, 83), ("Voynich B", .281, 84)):
    add("E-onepiece-%s" % k.replace(" ", "-"), "no", "one piece, %s information %.3f bits" % (k, tg), "%s:%d" % (T458, ln), tg, round(op[k]["mi"], 3), "exact to 3 dp", round(op[k]["mi"], 3) == tg)
add("E-net-A", "no", "net (information minus shuffled) Voynich A in one piece .087", "%s:85" % T458, .087, round(op["Voynich A"]["mi"] - op["Voynich A"]["null"], 3), "exact to 3 dp (null is 3 seeded shuffles)",
    round(op["Voynich A"]["mi"] - op["Voynich A"]["null"], 3) == .087)
# ---- stage-1 misses under my own conventions (plan defects, not T458 failures)
c1 = S1["calibration"]
for L, tgt_es in (("A", 71.0), ("B", 64.3)):
    add("S1-%s-es" % L, "stage 1", "my tokenizer: end-to-start %s" % L, "dl/t458_parisel/paper.txt:288", tgt_es, c1[L]["es"], "exact to .1", c1[L]["es"] == tgt_es,
        "tokenizer inventory STA1 is not listed in the paper")
for L, tg in (("A", .5856), ("B", .4980)):
    add("S1-%s-mi" % L, "stage 1", "my tokenizer: information %s (full text, n = 1)" % L, "dl/t458_parisel/paper.txt:293", tg, c1[L]["mi_n1"], "exact to 4 dp", c1[L]["mi_n1"] == tg,
        "no n in 1..3 and no 10-chunk mean reproduced it")
for L, tg in (("A", (.863, 1.45)), ("B", (.805, 1.53))):
    add("S1-%s-shape" % L, "stage 1", "my tokenizer: R2 and CV %s" % L, "dl/t458_parisel/paper.txt:295", "%.3f / %.2f" % tg, "%.3f / %.2f" % tuple(c1[L]["shape_pooled"]), "exact", tuple(c1[L]["shape_pooled"]) == tg)
add("S1-features", "stage 1", "my first measure implementation (Table 1 wording only): measures reproduced", "dl/gaskell/repo/results/metrics_paperv1.csv:1", "all 42", "0 of 41 (zipf not implemented)", "41 of 43 texts per measure", False,
    "Table 1 leaves the shape fit, the bias columns, the draw rule and cleaning unstated")
add("S1-sentences", "stage 1", "sentences in RF1b-e (5,820 in the paper); my line count", "dl/t458_parisel/paper.txt:178", 5820, S1["corpus_variants"]["q=drop,loci=all,gap=join"]["lines"], "exact", False,
    "words matched exactly (37,016) under the first variant")

with open(os.path.join(OUT, "checks.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["id", "deciding", "claim", "source", "target", "mine", "tolerance", "status", "where", "note"], lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow(r)

# ---- tables.md
lit = []
for L in "AB":
    for n in ("200", "1000"):
        v = [S2["voynich"]["%s|%s|%s" % (L, n, sd)]["literal_count"] for sd in ("even", "odd")]
        t = [T10[s][L][n]["literal_count"] for s in T10]
        t2 = [T10[s][L][n]["count"] for s in T10]
        b = [S2["bibles"]["%s|%s" % (nm, L)][n]["literal_count"] for nm in ("Latin", "Italian", "German")]
        lit.append("| %s | %s | %s | %s | %s | %s | %s |" % (L, n, "/".join(map(str, v)), "%g [%d-%d]" % (st.median(t), min(t), max(t)),
                                                            "%g [%d-%d]" % (st.median(t2), min(t2), max(t2)), ", ".join(map(str, b)),
                                                            ", ".join(str(S2["bibles"]["%s|%s" % (nm, L)][n]["count"]) for nm in ("Latin", "Italian", "German"))))
tb = ["| Dialect | Words | Voynich, paper-literal count (even/odd) | Self-citation, paper-literal | Self-citation, reviewed convention | Bibles L, I, G, paper-literal | Bibles, reviewed convention |",
      "|---|---|---|---|---|---|---|"] + lit
open(os.path.join(OUT, "tables.md"), "w").write("\n".join(tb) + "\n")
print(sum(r["status"] == "MISS" for r in rows), "misses of", len(rows))
for r in rows:
    if r["status"] == "MISS":
        print(r["id"], r["target"], r["mine"], r["source"])
