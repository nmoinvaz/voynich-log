"""T575: B's paragraph-start jump: changed signs or a change of topic? Plan: results/t575/plan.md.
Usage: t575_topic.py REPO BIBLES WORK DL OUTDIR (check|run|final)
check: parse test and seed-0 reproduction of T556's Latin B no-swap line. run: arms a, b, b2 (20 seeds,
3 processes). final: controls, Voynich B, section split, verdict."""
import html, json, multiprocessing, random, re, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
import scorecard as SC  # noqa: E402
import t492_swaps as S  # noqa: E402
import t459_hands as H  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t448_abbreviated_latin import norm  # noqa: E402
from t453_disk import test  # noqa: E402

SEEDS, SEED0 = 20, 575
XML = None


def raw_chapters():
    """[(chapter id, [raw words])] from the CES markup; words as slot_types.bible tokenizes them."""
    t = XML.read_text(encoding="utf-8")
    ms = list(re.finditer(r"<div id='([^']+)' type='chapter'>", t))
    out = []
    for i, m in enumerate(ms):
        piece = t[m.end(): ms[i + 1].start() if i + 1 < len(ms) else len(t)]
        ws = []
        for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", piece, flags=re.S):
            cur = []
            for ch in unicodedata.normalize("NFC", html.unescape(seg).lower()):
                if unicodedata.category(ch)[0] in "LM": cur.append(ch)
                elif cur: ws.append("".join(cur)); cur = []
            if cur: ws.append("".join(cur))
        out.append((m[1], ws))
    return out


def clean(ws):
    return [tuple(w) for w in (norm(x).translate(S.MERGE) for x in ws) if w]


class Ctx:
    def __init__(self):
        self.chap = raw_chapters()
        flat = [w for _, ws in self.chap for w in ws]
        self.parse_ok = flat[:60000] == vx.bible("Latin")[:60000]
        self.latin = clean(flat[:60000])
        self.C = [(cid, clean(ws)) for cid, ws in self.chap]
        self.book = [cid.split(".")[1] for cid, _ in self.C]
        self.T = SC.structure("B")
        self.sk = SC.skeleton(self.T)
        self.scale = SC.mean_len(self.latin[:20000]) / SC.mean_len(SC.words(self.T))
        self.need = sum(n for pg in self.sk for n, _ in pg)


def layout(c, stream):
    return S.regroup([(f"p{i}", [(ln, j == 0) for para in pg for j, ln in enumerate(para)])
                      for i, pg in enumerate(SC.wrap_into(stream, c.sk, c.scale))])


def stream_a(c, s):
    o = 30000 if s == 0 else random.Random(SEED0 + s).randrange(0, len(c.latin) - c.need + 1)
    return c.latin[o:o + c.need], {"offset": o}


def stream_b(c, s):
    rnd = random.Random(SEED0 + s)
    paras = [(i, j, n) for i, pg in enumerate(c.sk) for j, (n, _) in enumerate(pg)]
    free = set(range(len(c.C))); pick = {}
    for i, j, n in sorted(paras, key=lambda x: (-x[2], x[0], x[1])):
        ok = sorted(k for k in free if len(c.C[k][1]) >= n)
        k = rnd.choice(ok); free.discard(k); pick[i, j] = k
    out = [w for i, pg in enumerate(c.sk) for j, (n, _) in enumerate(pg) for w in c.C[pick[i, j]][1][:n]]
    return out, {"books": len({c.book[k] for k in pick.values()})}


def stream_b2(c, s):
    rnd = random.Random(SEED0 + 1000 + s)
    books = sorted(set(c.book)); out = []; fall = 0; freeall = set(range(len(c.C)))
    pick = {}
    for i, pg in enumerate(c.sk):
        k = len(pg)
        cand = [b for b in books if sum(1 for q in freeall if c.book[q] == b) >= k]
        b = rnd.choice(cand) if cand else None
        for j, (n, _) in sorted(enumerate(pg), key=lambda x: -x[1][0]):
            ok = sorted(q for q in freeall if c.book[q] == b and len(c.C[q][1]) >= n) if b else []
            if not ok: ok = sorted(q for q in freeall if len(c.C[q][1]) >= n); fall += 1
            q = rnd.choice(ok); freeall.discard(q); pick[i, j] = q
    out = [w for i, pg in enumerate(c.sk) for j, (n, _) in enumerate(pg) for w in c.C[pick[i, j]][1][:n]]
    return out, {"fallback": fall}


ARMS = {"a": stream_a, "b": stream_b, "b2": stream_b2}
CTX = None


def job(x):
    arm, s = x
    st, info = ARMS[arm](CTX, s)
    r = S.score(layout(CTX, st)); r.update(info); r["seed"] = s; r["arm"] = arm
    return r


def pct(xs, q):
    v = sorted(xs); k = (len(v) - 1) * q; f = int(k)
    return v[f] + (v[min(f + 1, len(v) - 1)] - v[f]) * (k - f)


def summ(rs):
    e = [r["diff"] for r in rs]; ps = [r["p"] for r in rs]
    return {"mean": sum(e) / len(e), "p5": pct(e, .05), "p50": pct(e, .5), "p95": pct(e, .95), "min": min(e), "max": max(e),
            "n_p05": sum(p < .05 for p in ps), "n_p01": sum(p < .01 for p in ps)}


def pagenames(L):
    pages, last = [], None
    for lang, pg, ws, st, _ in zl_lines(vx.REPO):
        if lang != L: continue
        if pg != last: pages.append(pg); last = pg
    return pages


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, out, mode = Path(sys.argv[1]), Path(sys.argv[5]), sys.argv[6]
    XML = Path(sys.argv[2]) / "Latin.xml"
    H.page_info.__defaults__ = (Path(sys.argv[4]) / "ivtff/ZL3b-n.txt",)
    CTX = Ctx(); c = CTX
    if mode == "check":
        print("chapters", len(c.C), "books", len(set(c.book)), "words", sum(len(w) for _, w in c.C), "first-60000 parse equals vx.bible:", c.parse_ok)
        print("latin60", len(c.latin), "need", c.need, "scale", round(c.scale, 4), "pages", len(c.sk), "paras", sum(map(len, c.sk)))
        for arm in ("a", "b", "b2"):
            r = job((arm, 0)); print(arm, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
        print("T556 B no-swap: 303/1209 +0.0014 p 0.3255")
    elif mode == "run":
        with multiprocessing.Pool(3) as pool:
            res = {a: pool.map(job, [(a, s) for s in range(SEEDS)]) for a in ARMS}
        json.dump({"arms": res, "parse_ok": c.parse_ok}, open(out / "arms.json", "w"), indent=1)
        for a, rs in res.items(): print(a, summ(rs))
    else:
        d = json.load(open(out / "arms.json")); R = d["arms"]; sm = {a: summ(R[a]) for a in R}
        a0 = R["a"][0]
        rep = (a0["across"], a0["within"], round(a0["diff"], 4), round(a0["p"], 4)) == (303, 1209, 0.0014, 0.3255)
        ca = sm["a"]["n_p05"] <= 2; cb = sm["b"]["n_p05"] >= 10
        lines = ["## T575: topic breaks at paragraph starts, Latin in B's layout", "",
                 f"Parse: {len(c.C)} chapters; first 60,000 words equal vx.bible: {d['parse_ok']}. Seed 0 of (a) reproduces T556's Latin B no-swap line: {rep}.", "",
                 "### Effect distributions (20 seeds; effect = JSD across minus within)", "",
                 "| Arm | Mean | P5 | Median | P95 | Min | Max | p < .05 | p < .01 |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        names = {"a": "(a) running text", "b": "(b) new chapter per paragraph", "b2": "(b2) one book per page, new chapter per paragraph (exploratory)"}
        for a in R:
            s = sm[a]; lines.append(f"| {names[a]} | {s['mean']:+.4f} | {s['p5']:+.4f} | {s['p50']:+.4f} | {s['p95']:+.4f} | {s['min']:+.4f} | {s['max']:+.4f} | {s['n_p05']}/20 | {s['n_p01']}/20 |")
        lines += ["", f"Control (a) clean (p > .05 on at least 18 of 20, i.e. p < .05 on at most 2): {ca} ({20 - sm['a']['n_p05']}/20)",
                  f"Control (b) shows a jump (p < .05 on at least 10 of 20): {cb} ({sm['b']['n_p05']}/20)", ""]
        res = {"sm": sm, "ctrl_a": ca, "ctrl_b": cb, "repro": rep}
        if ca and cb and rep:
            T = c.T; names_ = pagenames("B"); assert len(names_) == len(T)
            rows = S.pairs(T); v = S.score(T); res["voynich"] = v
            info = H.page_info(); sec = {i: info[p]["section"] for i, p in enumerate(names_)}
            lines += ["### Voynich B (ZL)", "", "| Text | Across pairs | Within pairs | JSD across | JSD within | Effect | p |", "|---|---:|---:|---:|---:|---:|---:|", S.row("Voynich B", v), ""]
            e = v["diff"]; lo, hi = sm["b"]["p5"], sm["b"]["p95"]
            if lo <= e <= hi: verdict, why = "explained by topic", f"+{e:.4f} inside (b) P5-P95 [{lo:+.4f}, {hi:+.4f}]"
            elif e > hi: verdict, why = ("swap-like" if ca else "undecided"), f"+{e:.4f} above (b) P95 {hi:+.4f}"
            else: verdict, why = "undecided", f"{e:+.4f} below (b) P5 {lo:+.4f}"
            lines += [f"Verdict: **{verdict}** ({why})", "", "### Voynich B by section (descriptive)", "",
                      "| Section | Pages | Across pairs | Within pairs | JSD across | JSD within | Effect | p |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
            nm = {"H": "herbal", "S": "stars", "B": "biological", "T": "text", "C": "other (C)"}; sc = {}
            for k in ("H", "B", "S", "T", "C"):
                sub = [r for r in rows if sec[r[0]] == k]; npg = sum(1 for x in sec.values() if x == k)
                r = test(sub, lambda g: g == "across"); sc[k] = r
                lines.append(f"| {nm[k]} ({k}) | {npg} | {r['marked']} | {r['starts'] - r['marked']} | {r['m']:.4f} | {r['o']:.4f} | {r['diff']:+.4f} | {r['p']:.4f} |")
            res["sections"] = sc; res["verdict"] = verdict
        else:
            lines.append("Verdict: **control-failed** (" + ("topic arm too weak to decide; " if not cb else "") + ("(a) not clean; " if not ca else "") + ("seed-0 reproduction failed; " if not rep else "") + "Voynich not compared)")
            res["verdict"] = "control-failed"
        (out / "t575.md").write_text("\n".join(lines) + "\n"); json.dump(res, open(out / "t575.json", "w"), indent=1, default=str)
        print("\n".join(lines))
