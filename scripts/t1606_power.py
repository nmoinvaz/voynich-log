"""T1606, added after the positive control missed: what the best possible fit could have seen.

For each planted draw of the gate, rebuilt from its seed, the two-state model is given the planted
means, overdispersion and weight. Reports how many pages it then places correctly, and twice its
log likelihood gain over the fitted one-state model.

It also maximizes each planted draw a second way, without EM: a compass search over all five
parameters from the planted values and from the 20 fixed starts. The last column is the most that
search raised dBIC above the gate's value. No two-state fit of the manuscript is run.
Usage: t1606_power.py DL OUT_DIR
"""
import json, math, random, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1606_lib as L  # noqa: E402

median = lambda v: (sorted(v)[len(v) // 2 - 1] + sorted(v)[len(v) // 2]) / 2


def compass(pairs, mult, v):
    """Highest mixture log likelihood by coordinate moves of a halving step."""
    box = [(-20.0, 20.0), *L.BOUNDS, *L.BOUNDS]
    v = [max(lo, min(hi, t)) for t, (lo, hi) in zip(v, box)]
    f = lambda u: L.mix(pairs, mult, L.expit(u[0]), [u[1:3], u[3:5]])[0]
    best, step = f(v), 1.0
    while step > 1e-3:
        moved = False
        for i, (lo, hi) in enumerate(box):
            for d in (step, -step):
                u = v[:i] + [max(lo, min(hi, v[i] + d))] + v[i + 1:]
                new = f(u)
                if new > best + 1e-9: v, best, moved = u, new, True; break
        if not moved: step /= 2
    return best


def main(dl, out):
    print("| Cell | Pages | Pages placed, median of 20 (bar .85) | 2 x gain, median | 2 x gain, max | Needed | Direct search over EM, max dBIC |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for name in ("GC2a", "ZL3b"):
        pages = L.load(dl, name)
        gate = json.loads(Path(out, f"pos_{name}.json").read_text())
        for g in "AB":
            ns = [p["n"] for p in pages if p["L"] == g]
            cell = gate["languages"][g]
            means, rho = cell["means"], cell["rho"]
            acc, gain, extra = [], [], []
            for i in range(len(cell["draws"])):
                r = random.Random(f"1606-pos-{name}-{g}-{i}")
                truth = [0] * round(.6 * len(ns)); truth += [1] * (len(ns) - len(truth)); r.shuffle(truth)
                fake = [(L.draw(r, n, means[s], rho), n) for s, n in zip(truth, ns)]
                pairs, mult, where = L.group(fake)
                ll, post = L.mix(pairs, mult, truth.count(0) / len(ns), [[L.logit(m), L.logit(rho)] for m in means])
                acc.append(sum((post[j] > .5) == (t == 0) for j, t in zip(where, truth)) / len(ns))
                one = L.fit_one(fake)["ll"]
                gain.append(2 * (ll - one))
                starts = [[L.logit(truth.count(0) / len(ns)), *[t for m in means for t in (L.logit(m), L.logit(rho))]]]
                starts += [[L.logit(s["w"]), *[L.logit(t) for c in s["comps"] for t in c]] for s in L.STARTS]
                direct = 2 * (max(compass(pairs, mult, v) for v in starts) - one) - 3 * math.log(len(ns))
                extra.append(direct - cell["draws"][i]["dbic"])
            print(f"| {name} {g} | {len(ns)} | {median(acc):.3f} | {median(gain):+.1f} | {max(gain):+.1f} "
                  f"| {10 + 3 * math.log(len(ns)):.1f} | {max(extra):+.3f} |")


if __name__ == "__main__":
    main(*sys.argv[1:])
