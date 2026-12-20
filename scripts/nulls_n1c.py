"""Null screen N1c: post-hoc null words need all three junction signs at once (left unlinked, right unlinked, bridge linked).
Rules: results/nulls/RULES.md (N1c). Usage: nulls_n1c.py REPO BIBLES WORK DL OUT.md"""
import collections, json, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import nulls_screen as NS  # noqa: E402
import nulls_mix as MX  # noqa: E402

T = NS.T
NMIN, LA = 10, 10.0


def lik3(paras):
    tb = [NS.tables(paras, 0), NS.tables(paras, 1)]; acc = collections.defaultdict(lambda: [0, 0.0, 0.0, 0.0])
    for pi, p in enumerate(paras):
        t = tb[1 - pi % 2]
        for l in p["lines"]:
            for k in range(1, len(l) - 1):
                w, x, y = l[k], l[k - 1][-1], l[k + 1][0]
                pxf, px = MX.prob(t["left"], w[0], x); pyl, py = MX.prob(t["right"], w[-1], y); pyx, pyb = MX.prob(t["bridge"], x, y)
                a = acc[w]; a[0] += 1; a[1] += math.log(px / pxf); a[2] += math.log(pyx / pyb); a[3] += math.log(py / pyl)
    return acc


def flags(paras, nulls):
    acc = lik3(paras); pl = set(nulls); out = []
    for w, (n, lL, lB, lR) in acc.items():
        if n < NMIN: continue
        la = lL + lB + lR; f = la >= LA and lL > 0 and lB > 0 and lR > 0; f1b = la >= LA
        if f or f1b or w in pl: out.append(dict(w="".join(w), planted=w in pl, n=n, lL=lL, lB=lB, lR=lR, la=la, n1c=f, n1b=f1b))
    return out


def texts(repo, dl, rd):
    rows = T.zl_lines(repo); hdr = T.headers(repo); pl = T.pliny(dl, range(20, 28))
    for lg in "AB":
        V = T.build(rows, lg, hdr); n4 = NS.pick_nulls(V)
        yield lg, "voynich", V, [], "voynich"
        yield lg, "latin (fresh offset)", T.latin(V, pl, 20000 if lg == "A" else 40000), [], "fresh"
        for r in (.03, .05):
            for s in (21, 22, 23): yield lg, f"voynich+posthoc {r:.0%} s{s}", NS.plant(V, n4, r, s), n4, "fresh"
        f = rd / f"t331_{lg}_s9.json"
        if f.exists(): yield lg, "t331 s9", NS.tup(json.loads(f.read_text())["base"]), [], "fresh"
        yield lg, "latin (N1b offset)", T.latin(V, pl, 0 if lg == "A" else 60000), [], "seen"
        for s in (7, 8):
            f = rd / (f"t331_{lg}.json" if s == 7 else f"t331_{lg}_s{s}.json"); d = json.loads(f.read_text())
            yield lg, f"t331 s{s}", NS.tup(d["base"]), [], "seen"
            yield lg, f"t331+onthefly s{s}", NS.tup(d["with_nulls"]), [tuple(w) for w in d["nulls"]], "seen"
        for s in (11, 12, 13): yield lg, f"voynich+posthoc 1% s{s}", NS.plant(V, n4, .01, s), n4, "seen"


if __name__ == "__main__":
    T.mx.setup(sys.argv[1], sys.argv[4]); repo, dl = Path(sys.argv[1]).resolve(), Path(sys.argv[4]); rd = Path(sys.argv[3]).parent / "results" / "nulls"
    rows, det = [], []
    for lg, name, P, nulls, kind in texts(repo, dl, rd):
        F = flags(P, nulls); pl = len(set(nulls))
        c = lambda k, p: sum(t[k] and t["planted"] == p for t in F)
        rows.append(f"| {lg} | {name} | {kind} | " + (f"{c('n1c', True)}/{pl}" if pl else "-") + f" | {c('n1c', False)} | {c('n1b', False)} |")
        det += [f"| {lg} | {name} | {t['w']} | {'yes' if t['planted'] else 'no'} | {t['n']} | {t['lL']:.1f} | {t['lB']:.1f} | {t['lR']:.1f} | {t['la']:.1f} | {'flag' if t['n1c'] else '-'} |"
                for t in sorted(F, key=lambda t: -t["la"]) if t["n1c"] or t["n1b"] or (t["planted"] and "5%" in name)]
        print(rows[-1], file=sys.stderr, flush=True)
    out = ["## N1c: post-hoc null words with all three junction signs\n",
           "Rules fixed in RULES.md (N1c) before running. Flag: Lambda_a = Lambda_L + Lambda_B + Lambda_R >= 10 nats with each side > 0, at least 10 mid-line tokens. "
           "kind: fresh = control not seen before the N1c rule; seen = text already scored under N1b (exploratory under N1c).\n",
           "| Layout | Text | Kind | N1c planted flagged | N1c other flagged | N1b other flagged (same text) |", "|---|---|---|---:|---:|---:|"] + rows
    out += ["\n### Flagged types (N1c or N1b) and planted types at 5%\n", "| Layout | Text | Type | Planted | Mid-line tokens | Lambda_L | Lambda_B | Lambda_R | Lambda_a | N1c |",
            "|---|---|---|---|---:|---:|---:|---:|---:|---|"] + det
    Path(sys.argv[5]).write_text("\n".join(out) + "\n")
