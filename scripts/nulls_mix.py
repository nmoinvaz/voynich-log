"""Null screen N1b/N2b: exact per-type likelihood ratios (content vs post-hoc null vs on-the-fly null) and a type mixture estimate
of the null token share. Rules: results/nulls/RULES.md (N1b / N2b section).
Usage: nulls_mix.py REPO BIBLES WORK DL OUT.jsonl   |   nulls_mix.py REPO BIBLES WORK DL --report OUT.jsonl"""
import collections, json, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import nulls_screen as NS  # noqa: E402

T = NS.T
NMIN, LA, LB, GRID = 10, 10.0, 5.0, [i * .0005 for i in range(601)]


def pick_list(paras, k, seed=4242):
    c = collections.Counter(w for p in paras for l in p["lines"] for w in l)
    pool = sorted(w for w, n in c.items() if 5 <= n <= 15 and 4 <= len(w) <= 6)
    return random.Random(seed).sample(pool, min(k, len(pool)))


def prob(tab, g, v):
    K = len(tab.vals); pm = (tab.marg[v] + .5) / (tab.n + .5 * K)
    pc = (tab.c[(g, v)] + .5) / (tab.cond[g] + .5 * K) if tab.cond[g] else pm
    return pc, pm


def lik(paras):
    tb = [NS.tables(paras, 0), NS.tables(paras, 1)]; acc = collections.defaultdict(lambda: [0, 0.0, 0.0, 0.0])
    for pi, p in enumerate(paras):
        t = tb[1 - pi % 2]
        for l in p["lines"]:
            for k in range(1, len(l) - 1):
                w, x, y = l[k], l[k - 1][-1], l[k + 1][0]
                pxf, px = prob(t["left"], w[0], x); pyl, _ = prob(t["right"], w[-1], y); pyx, _ = prob(t["bridge"], x, y)
                a = acc[w]; a[0] += 1; a[1] += math.log(pxf) + math.log(pyl); a[2] += math.log(px) + math.log(pyx); a[3] += math.log(px) + math.log(pyl)
    return acc


def mixture(acc, idx):
    """idx 2 = post-hoc, 3 = on-the-fly. Returns token share at the ML pi, the profile 95% interval of the share, and the ML pi."""
    ty = list(acc.values()); N = sum(a[0] for a in ty)

    def ll_share(pi):
        if pi == 0: return sum(a[1] for a in ty), 0.0
        lp, lq = math.log(pi), math.log(1 - pi); s = 0.0; sh = 0.0
        for a in ty:
            u, v = lp + a[idx], lq + a[1]; m = max(u, v); z = m + math.log(math.exp(u - m) + math.exp(v - m)); s += z; sh += a[0] * math.exp(u - z)
        return s, sh / N
    vals = [ll_share(pi) for pi in GRID]; best = max(range(len(GRID)), key=lambda i: vals[i][0]); top = vals[best][0]
    inside = [vals[i][1] for i in range(len(GRID)) if vals[i][0] >= top - 1.92]
    return dict(share=vals[best][1], lo=min(inside), hi=max(inside), pi=GRID[best], at_edge=best == len(GRID) - 1)


def run(paras, nulls):
    NS.NMID = NMIN; rs, ntok = NS.screen(paras); R = {tuple(r["glyphs"]): r for r in rs}; acc = lik(paras); pl = set(nulls); types = []
    for w, a in acc.items():
        if a[0] < NMIN: continue
        r = R.get(w, {}); la, lb = a[2] - a[1], a[3] - a[1]
        f1 = la >= LA; f2 = lb >= LB and r.get("n_pages", 0) >= NS.NPAGE and r.get("D", 9) <= 1.5
        if f1 or f2 or w in pl or la >= 0 or lb >= 0:
            types.append(dict(w="".join(w), glyphs=list(w), n_mid=a[0], La=la, Lb=lb, D=r.get("D"), n_pages=r.get("n_pages"),
                              rho_L=r.get("rho_L"), rho_R=r.get("rho_R"), rho_B=r.get("rho_B"), f1=f1, f2=f2))
    nmid = sum(a[0] for a in acc.values()); share_mid = sum(a[0] for w, a in acc.items() if w in pl) / nmid
    share_all = sum(w in pl for p in paras for l in p["lines"] for w in l) / ntok
    return dict(tokens=ntok, mid=nmid, share_mid=share_mid, share_all=share_all, n_types=sum(a[0] >= NMIN for a in acc.values()),
                mix_a=mixture(acc, 2), mix_b=mixture(acc, 3), types=types)


def texts(repo, dl, rd):
    rows = T.zl_lines(repo); hdr = T.headers(repo); pl = T.pliny(dl, range(20, 28))
    for lg in "AB":
        V = T.build(rows, lg, hdr); n4 = NS.pick_nulls(V); n40 = pick_list(V, 40)
        yield lg, "voynich", V, []
        yield lg, "latin", T.latin(V, pl, 0 if lg == "A" else 60000), []
        for r in (.01, .03, .05):
            for s in (11, 12, 13): yield lg, f"voynich+posthoc {r:.0%} s{s}", NS.plant(V, n4, r, s), n4
        yield lg, f"voynich+posthoc40 3% s11 ({len(n40)} types)", NS.plant(V, n40, .03, 11), n40
        for s, f in ((7, rd / f"t331_{lg}.json"), (8, rd / f"t331_{lg}_s8.json")):
            if not f.exists(): continue
            d = json.loads(f.read_text()); mn = [tuple(w) for w in d["nulls"]]
            yield lg, f"t331 s{s}", NS.tup(d["base"]), []
            yield lg, f"t331+onthefly s{s}", NS.tup(d["with_nulls"]), mn


def report(f):
    R = [json.loads(x) for x in Path(f).read_text().splitlines()]
    print("## Null screen N1b / N2b and mixture share\n\nRules fixed in RULES.md (N1b / N2b) before running. Lambda in nats, summed over a type's mid-line tokens. "
          f"N1b flag: Lambda_a >= {LA:.0f} (post-hoc null beats content). N2b flag: Lambda_b >= {LB:.0f} (left edge unlinked) and page dispersion D <= 1.5. "
          "Mixture: share of mid-line tokens assigned to null types at the maximum-likelihood type share, 95% profile interval.\n")
    print("| Layout | Text | Mid-line tokens | Planted share (mid-line) | Types >= 10 | N1b flagged (planted / other) | N2b flagged (planted / other) | "
          "Post-hoc mixture share [95%] | On-the-fly mixture share [95%] |\n|---|---|---:|---:|---:|---|---|---|---|")
    for d in R:
        pl = {tuple(w) for w in d["nulls"]}; ty = d["types"]
        cnt = lambda key: (f"{sum(t[key] and tuple(t['glyphs']) in pl for t in ty)}/{len(pl)} / " if pl else "- / ") + f"{sum(t[key] and tuple(t['glyphs']) not in pl for t in ty)}"
        m = lambda k: f"{d[k]['share']:.3f} [{d[k]['lo']:.3f}-{d[k]['hi']:.3f}]" + (" (edge)" if d[k]["at_edge"] else "")
        print(f"| {d['layout']} | {d['text']} | {d['mid']} | {d['share_mid']:.3f} | {d['n_types']} | {cnt('f1')} | {cnt('f2')} | {m('mix_a')} | {m('mix_b')} |")
    print("\n### Types flagged in unplanted texts, and the top candidates in the Voynich\n\n| Layout | Text | Type | Mid-line tokens | Lambda_a | Lambda_b | D | rho_L | rho_R | rho_B | Flags |\n|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|")
    fm = lambda v: "-" if v is None else f"{v:.2f}"
    for d in R:
        if d["nulls"]: continue
        ty = d["types"]; show = [t for t in ty if t["f1"] or t["f2"]]
        if d["text"] == "voynich": show = sorted(ty, key=lambda t: -max(t["La"], t["Lb"]))[:8]
        for t in show:
            print(f"| {d['layout']} | {d['text']} | {t['w']} | {t['n_mid']} | {t['La']:.1f} | {t['Lb']:.1f} | {fm(t['D'])} | {fm(t['rho_L'])} | {fm(t['rho_R'])} | {fm(t['rho_B'])} | "
                  f"{' '.join(k for k in ('f1', 'f2') if t[k]) or '-'} |")
    print("\n### Planted types\n\n| Layout | Text | Type | Mid-line tokens | Lambda_a | Lambda_b | D | N1b | N2b |\n|---|---|---|---:|---:|---:|---:|---|---|")
    for d in R:
        pl = {tuple(w) for w in d["nulls"]}
        if len(pl) > 4: continue
        for t in d["types"]:
            if tuple(t["glyphs"]) in pl:
                print(f"| {d['layout']} | {d['text']} | {t['w']} | {t['n_mid']} | {t['La']:.1f} | {t['Lb']:.1f} | {fm(t['D'])} | {'flag' if t['f1'] else '-'} | {'flag' if t['f2'] else '-'} |")


if __name__ == "__main__":
    if sys.argv[5] == "--report": report(sys.argv[6]); sys.exit()
    T.mx.setup(sys.argv[1], sys.argv[4]); repo, dl = Path(sys.argv[1]).resolve(), Path(sys.argv[4]); rd = Path(sys.argv[3]).parent / "results" / "nulls"
    with open(sys.argv[5], "w") as fo:
        for lg, name, P, nulls in texts(repo, dl, rd):
            d = run(P, nulls); d.update(layout=lg, text=name, nulls=[list(w) for w in nulls]); fo.write(json.dumps(d) + "\n"); fo.flush()
            print(lg, name, f"share {d['share_mid']:.3f}", "N1b", sum(t["f1"] for t in d["types"]), "N2b", sum(t["f2"] for t in d["types"]),
                  f"mix_a {d['mix_a']['share']:.3f}", f"mix_b {d['mix_b']['share']:.3f}", file=sys.stderr, flush=True)
