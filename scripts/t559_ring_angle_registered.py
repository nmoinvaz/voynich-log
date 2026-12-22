"""T559: ring labels lengthen with clock angle, tie to the first tied gap clockwise from the top. Plan: results/t559/plan.md.
Usage: t559_ring_angle_registered.py REPO BIBLES WORK DL OUT_DIR"""
import math, os, random, sys, tempfile
from pathlib import Path
from multiprocessing import Pool
sys.path.insert(0, str(Path(__file__).parent))
import t542_ring_angle as t542  # noqa: E402
import t527_ring_label_order as t527  # noqa: E402
import vx  # noqa: E402

SEED, NCTL, NMC, NMC_CTL, KEY = 559, int(os.environ.get("T559_NCTL", 400)), int(os.environ.get("T559_NMC", 200000)), 2000, "pos_first"
T527_RHO = 0.1649


def one_file(job):
    i, row = job; rnd = random.Random(f"{SEED}-{i}-{row}"); d = f"{TMP}/p{os.getpid()}"; os.makedirs(d, exist_ok=True)
    key, amount = {"none": (None, 0), "ang": (KEY, 1), "loc": ("loc", 1)}[row]
    S = t542.synth_runs(RINGS, key, amount, rnd); f = Path(d) / "syn.txt"; t542.write_syn(S, SECS, f)
    rings = t542.read_file(f)[0]
    assert [r["n"] for r in rings] == [r["n"] for r in RINGS], "layout changed on readback"
    assert all(a["pos_first"] == b["pos_first"] for a, b in zip(rings, RINGS)), "angle positions changed on readback"
    return row, t542.test(rings, KEY, rnd, NMC_CTL)["p"], t542.test(rings, "loc", rnd, NMC_CTL)["p"]


def controls(rings, secs, md):
    global RINGS, SECS, TMP
    RINGS, SECS = rings, secs; res = {}
    with tempfile.TemporaryDirectory() as TMP, Pool(4) as pl:
        jobs = [(i, r) for r in ("none", "ang", "loc") for i in range(NCTL)]
        for row, pa, pl_ in pl.imap_unordered(one_file, jobs, chunksize=8): res.setdefault(row, []).append((pa, pl_))
    sh = lambda row, k: sum(x[k] < .01 for x in res[row]) / len(res[row])
    R1, R2 = sh("ang", 0), sh("none", 0)
    md += ["## Controls (synthetic ZL-format files, real layout and clocks, real labels permuted within each ring, read back through the same parser)\n",
           f"Tie rule: first tied gap clockwise from the top. {NCTL} files per row; {NMC_CTL} permutation draws per file; p two-sided.\n",
           "| Row | Test scored | Share with p < .01 | Required |", "|---|---|---:|---|",
           f"| R1 planted lengthening by angle (+1 glyph over the ring) | angle | {R1:.3f} | >= .90 |",
           f"| R2 unplanted rings | angle | {R2:.3f} | <= .02 |",
           f"| R3 planted by locus order | angle | {sh('loc', 0):.3f} | descriptive |",
           f"| R3 planted by angle | locus order | {sh('ang', 1):.3f} | descriptive |",
           f"| R3 planted by locus order | locus order | {sh('loc', 1):.3f} | descriptive |",
           f"| R3 unplanted | locus order | {sh('none', 1):.3f} | descriptive |", "",
           f"Pass (R1, R2): {'yes' if R1 >= .9 and R2 <= .02 else 'NO'}.", ""]
    return R1 >= .9 and R2 <= .02


def wspear(rings, ka, kb):
    ws = []
    for r in rings:
        a, b = t527.midrank(r[ka]), t527.midrank(r[kb]); ma, mb = sum(a) / len(a), sum(b) / len(b)
        sa, sb = math.sqrt(sum((x - ma) ** 2 for x in a)), math.sqrt(sum((x - mb) ** 2 for x in b))
        ws.append((sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb), r["n"]))
    return sum(c * n for c, n in ws) / sum(n for _, n in ws)


def same_order(r, key): return sorted(range(r["n"]), key=lambda i: (r[key][i], i)) == r["loc"]


if __name__ == "__main__":
    dl, od = Path(sys.argv[4]), Path(sys.argv[5]); od.mkdir(parents=True, exist_ok=True)
    vx.setup(sys.argv[1], dl); rnd = random.Random(SEED)
    rings, runs, allr, info = t542.read_file(dl / "ivtff/ZL3b-n.txt")
    secs = {r["pg"]: info[r["pg"]]["section"] for r in rings}
    nl = lambda L: sum(r["n"] for r in L); nu = lambda L: sum(w is None for r in L for w in r["W"])
    gaps = lambda r: [(sorted(r["ang"])[(j + 1) % r["n"]] - sorted(r["ang"])[j]) % 360 for j in range(r["n"])]
    ties = sum(sum(x >= max(g) - 1 for x in g) > 1 for g in map(gaps, rings))
    same = {k: sum(same_order(r, k) for r in rings) for k in ("pos", "pos_first", "pos_last")}
    md = ["# T559 results\n", "## Structure (counted before scoring)\n",
          f"Rings: {len(rings)}; labels {nl(rings)}; unreadable {nu(rings)}. Rings with a tied largest gap (within 1 degree): {ties}.",
          "Rings whose angle order from the gap equals locus order, by tie rule: " + "; ".join(f"{k} {v} of {len(rings)}" for k, v in same.items()) + ".",
          f"Weighted mean Spearman of angle position (first-tie rule) with locus position: {wspear(rings, 'pos_first', 'loc'):.3f}.\n"]
    rho0, _ = t542.stat(rings, "loc"); c0 = abs(rho0 - T527_RHO) < .0005
    md += [f"C0 code check: locus-order statistic on the real rings {rho0:+.4f}; T527 reported {T527_RHO:+.4f}: {'pass' if c0 else 'FAIL'}.\n"]
    ok = controls(rings, secs, md)
    (od / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md), flush=True)
    if not (c0 and ok):
        (od / "results.md").write_text("\n".join(md + ["Verdict: control-failed. Ring statistic not scored.", ""])); print("control-failed"); sys.exit(0)
    sd = lambda s: math.sqrt(sum(x * x for x in s["null"]) / len(s["null"]))
    sF = t542.test(rings, KEY, rnd, NMC)
    v = "favored" if sF["rho"] > 0 and sF["p"] < .01 else "refuted" if sF["p"] > .2 else "undecided"
    md += ["## Manuscript score (registered)\n", "| Test | Statistic | Null sd | p (two-sided) | Bar |", "|---|---:|---:|---:|---|",
           f"| Ring: length vs angle from the gap, tie to first | {sF['rho']:+.4f} | {sd(sF):.4f} | {sF['p']:.5f} | favored rho > 0 and p < .01; refuted p > .2 |", "",
           f"Verdict: {v}.", "", "### Per ring (angle, tie to first)\n"]
    t542.run_table(rings, KEY, sF["det"], md)
    md += ["## Descriptive and sensitivity (not used for the verdict)\n", "| Test | Rings | Labels | rho | p |", "|---|---:|---:|---:|---:|"]
    def row(nm, sub, key):
        if not sub: md.append(f"| {nm} | 0 | 0 | | |"); return
        t = t542.test(sub, key, rnd, 100000); md.append(f"| {nm} | {len(sub)} | {nl(sub)} | {t['rho']:+.4f} | {t['p']:.4f} |")
    for k, nm in (("pos_last", "Angle, tie to last tied gap"), ("pos", "Angle, T542 default tie (nearest 10:03)")):
        row(nm, rings, k)
    row("Locus order, all rings (T527)", rings, "loc")
    for k, nm in (("pos", "T542 default rule"), ("pos_first", "fixed rule")):
        D = [r for r in rings if not same_order(r, k)]; S = [r for r in rings if same_order(r, k)]
        row(f"Locus order, rings where angle differs from locus order ({nm})", D, "loc")
        row(f"Angle (first), same rings ({nm})", D, KEY)
        row(f"Angle (first), rings where angle equals locus order ({nm})", S, KEY)
    md.append("")
    (od / "results.md").write_text("\n".join(md)); print("\n".join(md[-40:]))
