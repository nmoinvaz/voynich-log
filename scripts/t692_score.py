"""T692 score phase: items 6 and 10 per hand, T389's core functions unchanged. Run only after the gate is appended to plan.md.
Usage: t692_score.py REPO BIBLES SCRIPTS DL OUTDIR ITEM READING     ITEM: 6 | 10
Writes OUTDIR/score_ITEM_READING.json."""
import collections, json, random, statistics, sys
from pathlib import Path
ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t692_common as C  # noqa: E402
import t692_gate as GT  # noqa: E402
sys.argv = ARGS
P, EL = C.P, C.EL
NBOOT6, NBOOT10, THR10 = 500, 200, 0.7767881393774853  # T389 V10, the ZL3b pooled min(A, B); plan.md says .777 rounded


def boot_pages(L, r):
    pg = sorted({l[1] for l in L}); by = collections.defaultdict(list)
    for l in L: by[l[1]].append(l)
    out = []
    for k, p in enumerate(r.choice(pg) for _ in pg): out += [(a, f"{b}#{k}", *rest) for a, b, *rest in by[p]]
    return out


def item6(L, r):
    x = P.item6(dict(L=L)); res = x["res"]
    pks = sorted(GT.fast_peak(boot_pages(L, r)) for _ in range(NBOOT6))
    return dict(n=res["n"], oe0=res["oe"][0], oe_m2=res["oe"][-2], oe_p2=res["oe"][2], z0=res["z0"], peak=res["peak"], positive=x["positive"],
                fast_peak=GT.fast_peak(L), boot_lo=pks[int(.025 * NBOOT6)], boot_hi=pks[int(.975 * NBOOT6) - 1])


def item10(L, r):
    out = {}
    for lg in "AB":
        ws = [tuple(w) for l in L if l[0] == lg for w in l[2] if len(w) >= 2]
        if len(ws) <= EL.N: continue
        v = EL.windows(ws, random.Random(EL.SEED)); sub = [l for l in L if l[0] == lg]; bs = []
        for _ in range(NBOOT10):
            w = [tuple(x) for l in boot_pages(sub, r) for x in l[2] if len(x) >= 2]
            if len(w) > EL.N: bs.append(EL.windows(w, random.Random(EL.SEED)))
        bs.sort(); sd = statistics.pstdev(EL.mf(ws[i:i + EL.N]) for i in range(0, len(ws) - EL.N, 25))
        out[lg] = dict(words=len(ws), value=v, boot_lo=bs[int(.025 * len(bs))], boot_hi=bs[int(.975 * len(bs)) - 1], window_sd=sd)
    if not out: return dict(layouts={}, value=None, positive=None)
    val = min(x["value"] for x in out.values())
    return dict(layouts=out, value=val, positive=val >= THR10)


if __name__ == "__main__":
    repo = Path(ARGS[1]).resolve(); outd = Path(ARGS[5]); item, reading = ARGS[6], ARGS[7]; P.setup(ARGS[1], ARGS[2], ARGS[4])
    G = C.by_hand(repo, reading); r = random.Random(692); res = {}
    f = item6 if item == "6" else item10
    for g in ["all", "1", "2", "3", "5", "A-1"]:
        res[g] = dict(lines=len(G[g]), **f(G[g], r)); print(item, reading, g, {k: v for k, v in res[g].items() if k != "layouts"}, flush=True)
    (outd / f"score_{item}_{reading}.json").write_text(json.dumps(res, indent=1))
