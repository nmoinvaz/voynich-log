"""T600: does hand 1's edge coupling drift through his pages? Plan: results/t600/plan.md.
Usage: python3 -I -B -u t600_practice_hand.py REPO BIBLES WORK DL OUTDIR controls|score
`score` refuses to run unless controls.json says both registered controls passed."""
import json, random, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import vx  # noqa: E402
import gates  # noqa: E402
import t459_hands as H  # noqa: E402
from t130_133 import zl_lines  # noqa: E402

BLOCK, PERMS = 1000, 2000
T176 = {"1": .137, "2": .261, "3": .246}


def ranks(xs):
    order = sorted(xs)
    return [order.index(v) + (order.count(v) + 1) / 2 for v in xs]


def spearman(a, b):
    a, b = ranks(a), ranks(b)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    den = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** .5
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / den if den else 0.0


def page_key(pg, info):
    m = re.fullmatch(r"f(\d+)([rv])(\d*)", pg)
    return (info[pg]["quire"], int(m[1]), m[2], int(m[3] or 0))


def load(repo, dl):
    """{hand: {page: [lines]}}, pages by binding order, plus page_info."""
    H.page_info.__defaults__ = (Path(dl) / "ivtff/ZL3b-n.txt",)
    info = H.page_info()
    by = {}
    for lang, pg, ws, _, _ in zl_lines(repo):
        h = info.get(pg, {}).get("hand")
        if h in T176: by.setdefault(h, {}).setdefault(pg, []).append([tuple(w) for w in ws])
    return {h: dict(sorted(p.items(), key=lambda kv: page_key(kv[0], info))) for h, p in by.items()}, info


def blocks(lines, n=BLOCK):
    """Contiguous blocks of exactly n words (a line is cut where the block ends); the short tail is dropped."""
    out, cur, k = [], [], 0
    for ln in lines:
        ln = list(ln)
        while ln:
            take = ln[:n - k]; cur.append(take); k += len(take); ln = ln[len(take):]
            if k == n: out.append(cur); cur, k = [], 0
    return out


def flat(pages): return [ln for p in pages for ln in p]


def edges(bs): return [gates.edge_excess(b) for b in bs]


def runon(bs, cut):
    return [sum(len(w) > cut for ln in b for w in ln) / sum(len(ln) for ln in b) for b in bs]


def p90(pages):
    L = sorted(len(w) for p in pages for ln in p for w in ln)
    return L[int(.9 * len(L))]


def perm_p(vals, rho, rnd):
    n, idx, hits = len(vals), list(range(len(vals))), 0
    for _ in range(PERMS):
        rnd.shuffle(idx); hits += spearman(idx, vals) >= rho - 1e-12
    return (1 + hits) / (1 + PERMS)


def swap_lines(pages1, lines2, share, rnd):
    """Hand-1 lines replaced, with chance share[block], by a hand-2 line of the same word count (block of the line's first word)."""
    by_n = {}
    for ln in lines2: by_n.setdefault(len(ln), []).append(ln)
    near = lambda n: by_n[min(by_n, key=lambda k: (abs(k - n), k))]
    out, k = [], 0
    for ln in flat(pages1):
        s = share[min(k // BLOCK, len(share) - 1)]
        out.append(rnd.choice(near(len(ln))) if rnd.random() < s else ln); k += len(ln)
    return out


def swap_words(pages1, words2, share, rnd):
    out, k = [], 0
    for ln in flat(pages1):
        new = []
        for w in ln:
            s = share[min(k // BLOCK, len(share) - 1)]; k += 1
            new.append(rnd.choice(words2) if rnd.random() < s else w)
        out.append(new)
    return out


def summary(rhos):
    s = sorted(rhos); n = len(s)
    return {"n": n, "median": s[n // 2], "p5": s[int(.05 * n)], "p95": s[int(.95 * n) - 1], "sd": (sum((x - sum(s) / n) ** 2 for x in s) / n) ** .5,
            "share_abs_lt_.3": sum(abs(x) < .3 for x in s) / n, "share_abs_lt_.65": sum(abs(x) < .65 for x in s) / n,
            "share_ge_.6": sum(x >= .6 for x in s) / n}


def controls(by, out):
    p1, p2 = by["1"], by["2"]
    nb = len(blocks(flat(p1.values())))
    res = {"blocks_hand1": nb}
    rnd = random.Random(60001); names = list(p1); rhos, noise = [], []
    for _ in range(200):
        rnd.shuffle(names)
        e = edges(blocks(flat(p1[n] for n in names))); rhos.append(spearman(range(len(e)), e)); noise += e
    res["shuffle"] = summary(rhos)
    res["shuffle"]["block_edge_mean"] = sum(noise) / len(noise)
    res["shuffle"]["block_edge_sd"] = (sum((x - sum(noise) / len(noise)) ** 2 for x in noise) / len(noise)) ** .5
    share = [.5 * i / (nb - 1) for i in range(nb)]
    lines2, words2 = flat(p2.values()), [w for ln in flat(p2.values()) for w in ln]
    rnd = random.Random(6000); rl, rw = [], []; ml = []
    for _ in range(200):
        e = edges(blocks(swap_lines(list(p1.values()), lines2, share, rnd))); rl.append(spearman(range(nb), e)); ml.append(e)
        e = edges(blocks(swap_words(list(p1.values()), words2, share, rnd))); rw.append(spearman(range(nb), e))
    res["planted_line"] = summary(rl); res["planted_word_beside"] = summary(rw)
    res["planted_line"]["mean_edge_by_block"] = [sum(c) / len(c) for c in zip(*ml)]
    e2 = edges(blocks(lines2)); res["hand2_blocks_edge_mean"] = sum(e2) / len(e2)
    res["control1_registered"] = res["shuffle"]["share_abs_lt_.3"] >= .9
    res["control1_calibrated_exploratory"] = res["shuffle"]["share_abs_lt_.65"] >= .95
    res["control2_registered"] = res["planted_line"]["median"] >= .6
    res["pass"] = res["control1_registered"] and res["control2_registered"]
    (out / "controls.json").write_text(json.dumps(res, indent=1) + "\n")
    s, pl, pw = res["shuffle"], res["planted_line"], res["planted_word_beside"]
    md = ["## T600 controls", "", f"Hand 1: {nb} blocks of {BLOCK} words. Hand-2 block edge excess (mean, binding order, unscored beyond this): "
          f"{res['hand2_blocks_edge_mean']:+.3f}.", "",
          "| Control | Result | Registered criterion | Verdict |", "|---|---|---|---|",
          f"| 1. 200 page-shuffles of hand 1 | median rho {s['median']:+.2f}, SD {s['sd']:.2f}, 5-95% {s['p5']:+.2f} to {s['p95']:+.2f}; "
          f"|rho| < .3 in {s['share_abs_lt_.3']:.1%}; block edge excess {s['block_edge_mean']:+.3f} (SD {s['block_edge_sd']:.3f}) | |rho| < .3 in >= 90% | "
          f"{'pass' if res['control1_registered'] else 'FAIL'} |",
          f"| 2. planted trend, whole lines swapped, 0 to 50% | median rho {pl['median']:+.2f}, 5-95% {pl['p5']:+.2f} to {pl['p95']:+.2f}; "
          f"rho >= .6 in {pl['share_ge_.6']:.1%} | median rho >= .6 | {'pass' if res['control2_registered'] else 'FAIL'} |",
          f"| 2b. planted trend, single words swapped (beside, decides nothing) | median rho {pw['median']:+.2f}, 5-95% {pw['p5']:+.2f} to {pw['p95']:+.2f}; "
          f"rho >= .6 in {pw['share_ge_.6']:.1%} | none | beside |",
          f"| 1b. exploratory calibration of control 1 | |rho| < .65 in {s['share_abs_lt_.65']:.1%} | >= 95% | "
          f"{'pass' if res['control1_calibrated_exploratory'] else 'fail'} (exploratory) |", "",
          f"Planted-trend mean edge excess by block: {' '.join(f'{v:+.3f}' for v in pl['mean_edge_by_block'])}.", "",
          f"**{'Both registered controls pass.' if res['pass'] else 'A registered control failed. The hands are not scored.'}**"]
    (out / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
    return res


def score(by, info, out):
    ctl = json.loads((out / "controls.json").read_text())
    if not ctl["pass"]: sys.exit("controls failed: not scoring")
    res = {}
    for h, pages in by.items():
        names = list(pages); cut = p90(pages.values()); bs = blocks(flat(pages.values())); e = edges(bs)
        rho = spearman(range(len(e)), e); rnd = random.Random(600)
        res[h] = {"blocks": len(bs), "edge": e, "rho": rho, "p": perm_p(e, rho, rnd), "p90": cut, "runon": runon(bs, cut)}
        res[h]["runon_rho"] = spearman(range(len(bs)), res[h]["runon"])
        rnd = random.Random(6002); qr = []
        for _ in range(200):
            g = {}
            for n in names: g.setdefault(info[n]["quire"], []).append(n)
            order = [n for q in sorted(g) for n in rnd.sample(g[q], len(g[q]))]
            ee = edges(blocks(flat(pages[n] for n in order))); qr.append(spearman(range(len(ee)), ee))
        res[h]["quire_only"] = summary(qr)
    r1, r2, r3 = (res[h]["rho"] for h in "123")
    flatB = all(abs(res[h]["rho"]) < .3 for h in "23")
    verdict = ("favored" if r1 >= .6 and res["1"]["p"] < .05 and flatB else "refuted" if abs(r1) < .2 else "undecided")
    res["verdict"] = verdict
    (out / "t600.json").write_text(json.dumps(res, indent=1) + "\n"); print(verdict)


if __name__ == "__main__":
    repo, out, mode = Path(sys.argv[1]), Path(sys.argv[5]), sys.argv[6]
    vx.setup(sys.argv[1], sys.argv[4]); out.mkdir(parents=True, exist_ok=True)
    by, info = load(repo, sys.argv[4])
    print({h: (len(p), sum(len(ln) for q in p.values() for ln in q), len(blocks(flat(p.values())))) for h, p in by.items()}, flush=True)
    controls(by, out) if mode == "controls" else score(by, info, out)
