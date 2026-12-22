"""T795: Timm's generator through T790's statistic, null, bar and plant. Plan: results/t795/plan.md.
Usage: t795_timm.py IVTFF_DIR DL_DIR OUTDIR PHASE [ARCHIVE_TEXT|READING]
PHASE: selftest | gen ARCHIVE_TEXT | gate READING | score
gen runs T458's port (needs numpy), checks seed 19 against the archived text, and writes texts/seed*.txt.gz.
gate writes gate_READING_SEED.json for the 20 texts; it never counts an observed X.
score refuses unless plan.sha256 matches plan.md and the texts, build log and every gate file exist."""
import gzip, hashlib, json, random, statistics, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t790_phrase as P  # noqa: E402

SEED, NTEXT, LINES, MINPASS = 795, 20, 3000, 10
VERDICT = ("ZL3b", "B")


def seeds(): return random.Random(SEED).sample(range(1, 10 ** 6), NTEXT)
def words_of(lines): return [w for l in lines for w in l.split()]


def need(out, readings=P.READINGS):
    if (out / "plan.sha256").read_text().split()[0] != hashlib.sha256((out / "plan.md").read_bytes()).hexdigest():
        raise SystemExit("plan.md changed after it was frozen")
    if not (out / "logs/build.log").exists(): raise SystemExit("build log missing")
    meta = json.loads((out / "texts.json").read_text())
    for s in seeds():
        f = out / f"texts/seed{s}.txt.gz"
        if hashlib.sha256(f.read_bytes()).hexdigest() != meta["sha256"][str(s)]: raise SystemExit(f"{f} changed")
        miss = [r for r in readings if not (out / f"gate_{r}_{s}.json").exists()]
        if miss: raise SystemExit(f"gate files missing for seed {s}: {miss}")


def text_lines(out, s): return [l.split() for l in gzip.decompress((out / f"texts/seed{s}.txt.gz").read_bytes()).decode().splitlines() if l.strip()]
def text(out, s): return [w for l in text_lines(out, s) for w in l]


def poured(pages, words, c):
    cp = P.cell(pages, c); n = sum(len(x) for _, _, ls in cp for x in ls)
    if n > len(words): raise SystemExit(f"text of {len(words)} words is short of the {n} the layout needs")
    return P.pour(cp, words, 0)


def own_pages(pages, lines):
    """B pages of the layout, each filled with whole lines of the text until its word count is nearest the layout page's."""
    out, k = [], 0
    for p, l, ls in P.cell(pages, "B"):
        want, got, grp = sum(len(x) for x in ls), 0, []
        while k < len(lines) and (not grp or abs(got + len(lines[k]) - want) < abs(got - want)):
            grp.append(lines[k]); got += len(lines[k]); k += 1
        if not grp: raise SystemExit("text of lines is short of the layout")
        out.append((p, l, grp))
    return out


def layout(pages, lines, c):
    return own_pages(pages, lines) if c == "B_own" else poured(pages, [w for l in lines for w in l], c)


def gate_one(pages, lines, c):
    P.SEED = SEED
    return P.gate(layout(pages, lines, c), "B" if c == "B_own" else c)


def cells_of(r): return P.CELLS + (("B_own",) if r == VERDICT[0] else ())


def gate_text(a):
    ivtff, out, r, s = a
    pages, lines = P.load(ivtff / P.FILE[r]), text_lines(out, s)
    res = {c: gate_one(pages, lines, c) for c in cells_of(r)}
    (out / f"gate_{r}_{s}.json").write_text(json.dumps(res, indent=1)); return r, s, {c: (round(g["bar"], 1), g["detected"], g["gate"]) for c, g in res.items()}


def observed(a):
    ivtff, out, r, s = a
    pages, lines = P.load(ivtff / P.FILE[r]), text_lines(out, s); gt = json.loads((out / f"gate_{r}_{s}.json").read_text()); res = {}
    for c in cells_of(r):
        x, w = P.stat([P.stream(p[2]) for p in layout(pages, lines, c)]); g = gt[c]; m = sum(g["neg"]) / P.NRUN
        res[c] = dict(X=x, within=w, bar=g["bar"], null_mean=m, rel=(x - m) / m, above=P.above(x, g["bar"]), gate=g["gate"], detected=g["detected"])
    return r, s, res


def verdict(rows, thresh):
    ok = [x for x in rows if x["gate"]]
    if len(ok) < MINPASS: return "untestable"
    share = sum(x["above"] for x in ok) / len(ok); med = statistics.median(x["rel"] for x in ok)
    return "matches" if med >= thresh and share >= .5 else "does not match"


def summary(rows):
    ok = [x for x in rows if x["gate"]]
    if not ok: return dict(texts=len(rows), passed=0)
    return dict(texts=len(rows), passed=len(ok), above=sum(x["above"] for x in ok), share=sum(x["above"] for x in ok) / len(ok),
                median_rel=statistics.median(x["rel"] for x in ok), median_X=statistics.median(x["X"] for x in ok),
                median_null_mean=statistics.median(x["null_mean"] for x in ok), min_rel=min(x["rel"] for x in ok), max_rel=max(x["rel"] for x in ok))


def generate(dl, archive, out):
    import t458_selfcite as port
    glyph = dl / "timm_gen/repo/source/src/main/java/de/voynich/text/Glyph.java"
    arch = [l.rstrip("\n") for l in open(archive, encoding="utf-8") if l.strip() and not l.startswith("#")]
    mine = port.generate(dl, 19, 1200)
    print("Glyph.java sha256", hashlib.sha256(glyph.read_bytes()).hexdigest())
    print("seed 19, 1200 lines equal to the archive text:", mine == arch, flush=True)
    if mine != arch: raise SystemExit("port check failed")
    (out / "texts").mkdir(exist_ok=True); meta = dict(seeds=seeds(), lines=LINES, sha256={}, words={})
    with ProcessPoolExecutor(4) as ex:
        for s, t in zip(seeds(), ex.map(port.one, [(dl, s, LINES) for s in seeds()])):
            f = out / f"texts/seed{s}.txt.gz"; f.write_bytes(gzip.compress(("\n".join(t) + "\n").encode(), mtime=0))
            meta["sha256"][str(s)] = hashlib.sha256(f.read_bytes()).hexdigest(); meta["words"][str(s)] = len(words_of(t))
            print("seed", s, "lines", len(t), "words", meta["words"][str(s)], flush=True)
    (out / "texts.json").write_text(json.dumps(meta, indent=1) + "\n")


def selftest():
    s = seeds(); assert len(set(s)) == NTEXT and s == seeds() and all(1 <= x < 10 ** 6 for x in s)
    assert words_of(["a b", "c"]) == ["a", "b", "c"]
    pages = [("p1", "A", [["x"] * 3, ["x"] * 2]), ("p2", "B", [["x"] * 4]), ("p3", "A", [["x"] * 1])]
    w = [f"w{i}" for i in range(20)]
    a = poured(pages, w, "A"); assert [[len(l) for l in ls] for _, _, ls in a] == [[3, 2], [1]] and a[0][2][0] == ["w0", "w1", "w2"] and a[1][2][0] == ["w5"]
    b = poured(pages, w, "B"); assert b[0][2][0] == ["w0", "w1", "w2", "w3"]
    assert [x[0] for x in poured(pages, w, "pooled")] == ["p1", "p2", "p3"] and poured(pages, w, "pooled")[2][2][0] == ["w9"]
    try: poured(pages, w[:5], "pooled"); raise AssertionError("short text accepted")
    except SystemExit: pass
    lines = [["a"] * n for n in (4, 5, 6, 3, 3, 9, 2, 2)]
    o = own_pages([("p1", "B", [["x"] * 9]), ("p2", "A", [["x"] * 50]), ("p3", "B", [["x"] * 6, ["x"] * 6]), ("p4", "B", [["x"] * 2])], lines)
    assert [[len(l) for l in ls] for _, _, ls in o] == [[4, 5], [6, 3, 3], [9]] and [x[0] for x in o] == ["p1", "p3", "p4"], o
    try: own_pages([("p1", "B", [["x"] * 9])] * 5, lines); raise AssertionError("short text accepted")
    except SystemExit: pass
    row = lambda rel, above=True, gate=True: dict(rel=rel, above=above, gate=gate)
    t = .248; good = [row(.3)] * 10
    assert verdict(good, t) == "matches" and verdict([row(.2)] * 10, t) == "does not match"
    assert verdict([row(.3)] * 5 + [row(.3, False)] * 5, t) == "matches" and verdict([row(.3)] * 4 + [row(.3, False)] * 6, t) == "does not match"
    assert verdict([row(.3, True, False)] * 11 + good[:9], t) == "untestable" and verdict([row(.3, True, False)] * 10 + good, t) == "matches"
    assert verdict([row(.1)] * 5 + [row(.3)] * 5, .2) == "matches" and verdict([row(.1)] * 6 + [row(.3)] * 4, .2) == "does not match"
    sm = summary([row(.1), row(.3), row(.5, False, False)] and [dict(X=1, null_mean=1, **row(.1)), dict(X=2, null_mean=1, **row(.3)), dict(X=9, null_mean=1, **row(.5, False, False))])
    assert sm["passed"] == 2 and abs(sm["median_rel"] - .2) < 1e-9 and sm["share"] == 1
    rng = random.Random(1); big = [(f"p{i}", "A" if i % 3 else "B", [[0] * 9 for _ in range(6)]) for i in range(30)]
    wd = [f"w{rng.randrange(30)}" for _ in range(2000)]; g = gate_one(big, [wd[i:i + 10] for i in range(0, 2000, 10)], "A"); assert g["bar"] >= min(g["neg"]) and len(g["planted"]) == P.NRUN and P.SEED == SEED
    print("selftest ok")


if __name__ == "__main__":
    ivtff, dl, out, phase = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
    if phase == "selftest": selftest()
    elif phase == "gen": generate(dl, sys.argv[5], out)
    elif phase == "gate":
        r = sys.argv[5]
        with ProcessPoolExecutor(4) as ex:
            for r, s, d in ex.map(gate_text, [(ivtff, out, r, s) for s in seeds()]): print(r, s, d, flush=True)
    elif phase == "score":
        need(out); t790 = json.loads((out.parent / "t790/score.json").read_text()); cells = {}
        with ProcessPoolExecutor(4) as ex: runs = list(ex.map(observed, [(ivtff, out, r, s) for r in P.READINGS for s in seeds()]))
        voy = {r: {c: dict(X=t790[r][c]["X"], null_mean=t790[r][c]["null_mean"], rel=(t790[r][c]["X"] - t790[r][c]["null_mean"]) / t790[r][c]["null_mean"]) for c in P.CELLS} for r in P.READINGS}
        thresh = voy[VERDICT[0]][VERDICT[1]]["rel"]
        res = {r: {c: dict(summary=summary([rs[c] for rr, s, rs in runs if rr == r]), texts={str(s): rs[c] for rr, s, rs in runs if rr == r}) for c in cells_of(r)} for r in P.READINGS}
        call = verdict([rs[VERDICT[1]] for rr, s, rs in runs if rr == VERDICT[0]], thresh)
        (out / "score.json").write_text(json.dumps(dict(call=call, threshold=thresh, voynich=voy, cells=res), indent=1)); print(call, json.dumps({r: {c: res[r][c]["summary"] for c in cells_of(r)} for r in P.READINGS}))
