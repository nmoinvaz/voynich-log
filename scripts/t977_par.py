"""T977: is a Currier B paragraph a vocabulary unit once the page seam stays out of it? Plan: results/t977/plan.md.

Usage: t977_par.py IVTFF_DIR DL_DIR OUTDIR PHASE [READING | OUTDIR_CHECK]
PHASE: selftest | margins | checks | gate READING | score
The null keeps each page's word stream and permutes the order of its paragraph sizes. Score computes no
manuscript C for a cell whose gate or checks fail.
"""
import html
import hashlib
import json
import random
import re
import statistics
import sys
import unicodedata
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t910_par as B  # noqa: E402

LANG, READINGS = "B", ("ZL3b", "IT2a")
RUNMAX, CHAPMIN, TIMMMAX, TIMMD, NSTART = 3, 16, 3, 1, 20


def rng_of(label): return random.Random(f"977:{label}")


def perm_cut(flat, sizes, rng):
    sizes = sizes[:]
    rng.shuffle(sizes)
    return B.cut(flat, sizes)


def perm_world(pages, rng):
    return [perm_cut([w for p in ps for w in p], [len(p) for p in ps], rng) for ps in pages]


def perm_draws(pages, rng, n):
    flats = [[w for p in ps for w in p] for ps in pages]
    sizes = [[len(p) for p in ps] for ps in pages]
    den = sum(k * (k - 1) for sz in sizes for k in sz)
    out = []
    for _ in range(n):
        num = 0
        for flat, sz in zip(flats, sizes):
            sz = sz[:]
            rng.shuffle(sz)
            i = 0
            for k in sz:
                num += B.pair_count(flat[i:i + k]); i += k
        out.append(num / den)
    return out


def gate_cell(args):
    ivtff, reading = args
    pages, tag = B.load(ivtff, reading, LANG), f"{reading}:B"
    plants, fps = [], []
    for k in range(B.PLANTS):
        r = rng_of(f"{tag}:plant:{k}")
        w = B.home(B.exchange(pages, r), B.SHARE, r)
        plants.append(B.score_of(B.stat(w), perm_draws(w, r, B.DRAWS)))
        r = rng_of(f"{tag}:fp:{k}")
        w = perm_world(pages, r)
        fps.append(B.score_of(B.stat(w), perm_draws(w, r, B.DRAWS)))
    return dict(cell=tag, margins=B.margins(pages), detected=sum(x["p"] < B.ALPHA for x in plants) / B.PLANTS,
                false_positive=sum(x["p"] < B.ALPHA for x in fps) / B.PLANTS,
                plant_excess=statistics.mean(x["excess"] for x in plants),
                plants=[round(x["p"], 6) for x in plants], fps=[round(x["p"], 6) for x in fps])


def bible_chapters(dl):
    t = (Path(dl) / "bible/Latin.xml").read_text(encoding="utf-8")
    ms = list(re.finditer(r"<div id='([^']+)' type='chapter'>", t))
    out = []
    for i, m in enumerate(ms):
        piece = t[m.end(): ms[i + 1].start() if i + 1 < len(ms) else len(t)]
        ws = []
        for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", piece, flags=re.S):
            ws += re.findall(r"[^\W\d_]+", unicodedata.normalize("NFC", html.unescape(seg).lower()))
        out.append(ws)
    return out


def run_layout(pages, flat, rng):
    start = rng.randrange(len(flat) - sum(len(p) for ps in pages for p in ps))
    return B.poured(pages, flat[start:])


def chapter_layout(pages, chapters, rng):
    flat = [w for c in chapters for w in c]
    off = [sum(len(c) for c in chapters[:i]) for i in range(len(chapters))]
    pick = rng.sample(range(len(chapters)), sum(map(len, pages)))
    ids, out, j = {}, [], 0
    for ps in pages:
        q = []
        for p in ps:
            o = off[pick[j]]; j += 1
            q.append([ids.setdefault(flat[(o + x) % len(flat)], len(ids)) for x in range(len(p))])
        out.append(q)
    return out


def check_task(args):
    ivtff, dl, reading, arm = args
    pages, tag = B.load(ivtff, reading, LANG), f"{reading}:B"
    rows = {}
    if arm == "timm":
        for s, words in B.timm_texts().items():
            w = B.poured(pages, words)
            rows[str(s)] = B.score_of(B.stat(w), perm_draws(w, rng_of(f"{tag}:timm:{s}"), B.DRAWS))
    else:
        chapters = bible_chapters(dl)
        flat = [w for c in chapters for w in c]
        for k in range(NSTART):
            r = rng_of(f"{tag}:{arm}:{k}")
            w = run_layout(pages, flat, r) if arm == "bible_run" else chapter_layout(pages, chapters, r)
            rows[str(k)] = B.score_of(B.stat(w), perm_draws(w, r, B.DRAWS))
    return reading, arm, dict(supported=sum(x["p"] < B.ALPHA for x in rows.values()), texts=len(rows),
                              mean_D=statistics.mean(x["D"] for x in rows.values()), rows=rows)


def status(gate, checks):
    """control-failed outranks untestable; every reason is listed."""
    cf, ut = [], []
    if gate["false_positive"] > B.FPMAX: cf.append("false positives")
    t, r, c = (checks[a] for a in ("timm", "bible_run", "bible_chap"))
    if t["supported"] >= TIMMMAX or t["mean_D"] > TIMMD: cf.append("Timm")
    if r["supported"] > RUNMAX: cf.append("running Bible")
    if gate["detected"] < B.BAR: ut.append("plant detection")
    if c["supported"] < CHAPMIN: ut.append("chaptered Bible")
    return ("control-failed", cf) if cf else ("untestable", ut) if ut else ("ok", [])


def need(out):
    if (out / "plan.sha256").read_text().split()[0] != hashlib.sha256((out / "plan.md").read_bytes()).hexdigest():
        raise SystemExit("plan.md changed after it was frozen")
    for r in READINGS:
        for kind in ("gate", "checks"):
            if not (out / f"{kind}_{r}_B.json").exists(): raise SystemExit(f"{kind} file missing for {r}")


def score(ivtff, out):
    need(out); cells = {}
    for r in READINGS:
        gate = json.loads((out / f"gate_{r}_B.json").read_text()); checks = json.loads((out / f"checks_{r}_B.json").read_text())
        st, why = status(gate, checks); cell = dict(status=st, why=why, detected=gate["detected"], false_positive=gate["false_positive"],
                                                   plant_excess=gate["plant_excess"], timm=checks["timm"]["supported"], timm_mean_D=checks["timm"]["mean_D"],
                                                   bible_run=checks["bible_run"]["supported"], bible_chap=checks["bible_chap"]["supported"])
        if st == "ok":
            pages = B.load(ivtff, r, LANG); c = B.stat(pages)
            sc = B.score_of(c, perm_draws(pages, rng_of(f"{r}:B:real"), B.DRAWS))
            ex = B.score_of(c, B.null_draws(pages, rng_of(f"{r}:B:real_exchange"), B.DRAWS, "exchange"))
            cell.update(score=sc, exchange_null=ex, call=B.verdict_cell(sc, dict(status="ok", plant_excess=gate["plant_excess"])))
        else: cell["call"] = st
        cells[r] = cell
    placebo = [cells[r]["timm"] >= 10 for r in READINGS]
    lang = B.verdict_language([(r, "B") for r in READINGS], [cells[r]["call"] for r in READINGS], placebo)
    (out / "score.json").write_text(json.dumps(dict(language_B=lang, cells=cells), indent=1) + "\n")
    print(lang); [print(r, v["call"], v["why"], round(v["score"]["excess"] * 100, 2) if "score" in v else "-") for r, v in cells.items()]


def selftest():
    assert rng_of("a").random() == rng_of("a").random() != rng_of("b").random()
    r = rng_of("t")
    pages = [[[r.randrange(6) for _ in range(n)] for n in (10, 12, 15, 11)] for _ in range(5)]
    w = perm_world(pages, r)
    assert all(sorted(sum(a, [])) == sorted(sum(b, [])) for a, b in zip(w, pages))
    assert all(sum(a, []) == sum(b, []) for a, b in zip(w, pages)), "stream must stay fixed"
    assert all(sorted(map(len, a)) == sorted(map(len, b)) for a, b in zip(w, pages))
    assert any([len(p) for p in a] != [len(p) for p in b] for a, b in zip(w, pages))
    big = [[[r.randrange(30) for _ in range(40 + 3 * i)] for i in range(5)] for _ in range(20)]
    one = perm_draws(big, rng_of("n"), 4)
    q = rng_of("n"); ref = [B.stat(perm_world(big, q)) for _ in range(4)]
    assert all(abs(a - b) < 1e-12 for a, b in zip(one, ref)) and len(set(one)) == 4
    blocks = [t for n, t in ((15, 0), (10, 1), (20, 2)) for _ in range(n)]
    real = [B.cut(blocks, [15, 10, 20])]
    dd = perm_draws(real, rng_of("d"), 50)
    assert B.stat(real) >= max(dd) and sum(x < B.stat(real) for x in dd) >= 30
    assert B.stat(B.home(B.exchange(big, r), B.SHARE, r)) > 1.08 * B.stat(B.exchange(big, r))
    chapters = [[f"c{i}w{j % 7}" for j in range(30 + i)] for i in range(40)]
    lay = chapter_layout([[[0] * 10, [0] * 12]], chapters, rng_of("c"))
    assert [len(p) for p in lay[0]] == [10, 12] and 8 <= len({x for p in lay[0] for x in p}) <= 14
    flat = [f"w{i}" for i in range(1000)]
    rl = run_layout([[[0] * 10, [0] * 12]], flat, rng_of("r"))
    assert sum(len(p) for p in rl[0]) == 22 and len(set(rl[0][0] + rl[0][1])) == 22
    assert all(run_layout([[[0] * 10, [0] * 12]], flat[:23], rng_of(f"r{k}")) for k in range(20))
    ok = dict(false_positive=0, detected=1)
    chk = lambda t=0, d=0, run=0, ch=20: dict(timm=dict(supported=t, mean_D=d), bible_run=dict(supported=run), bible_chap=dict(supported=ch))
    assert status(ok, chk())[0] == "ok"
    assert status(ok, chk(t=3))[0] == "control-failed" and status(ok, chk(t=2))[0] == "ok"
    assert status(ok, chk(d=1.01))[0] == "control-failed" and status(ok, chk(d=1))[0] == "ok"
    assert status(ok, chk(run=4))[0] == "control-failed" and status(ok, chk(run=3))[0] == "ok"
    assert status(ok, chk(ch=15))[0] == "untestable" and status(ok, chk(ch=16))[0] == "ok"
    assert status(dict(false_positive=.11, detected=1), chk())[0] == "control-failed" and status(dict(false_positive=.1, detected=1), chk())[0] == "ok"
    assert status(dict(false_positive=0, detected=.79), chk())[0] == "untestable" and status(dict(false_positive=0, detected=.8), chk())[0] == "ok"
    assert status(dict(false_positive=.2, detected=.5), chk(ch=0)) == ("control-failed", ["false positives"])
    print("selftest ok")


if __name__ == "__main__":
    ivtff, dl, out, phase = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
    if phase == "selftest": selftest()
    elif phase == "margins": print(json.dumps({r: B.margins(B.load(ivtff, r, LANG)) for r in READINGS}))
    elif phase == "gate":
        r = sys.argv[5]; res = gate_cell((ivtff, r))
        (out / f"gate_{r}_B.json").write_text(json.dumps(res, indent=1) + "\n"); print({k: v for k, v in res.items() if k not in ("plants", "fps")})
    elif phase == "checks":
        res = {r: {} for r in READINGS}
        with ProcessPoolExecutor(4) as ex:
            for r, arm, d in ex.map(check_task, [(ivtff, dl, r, a) for r in READINGS for a in ("timm", "bible_run", "bible_chap")]):
                res[r][arm] = d; print(r, arm, d["supported"], d["texts"], round(d["mean_D"], 2), flush=True)
        for r in READINGS: (out / f"checks_{r}_B.json").write_text(json.dumps(res[r], indent=1) + "\n")
    elif phase == "score": score(ivtff, out)
