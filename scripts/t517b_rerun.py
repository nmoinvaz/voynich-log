"""T517b: follow-up to t517 after its control missed the .05 limit by sampling noise (plan.md, Addendum A).
Exact false-alarm rate of the held-out test, planted power with a new seed, then the held-out score.
Usage: t517b_rerun.py REPO BIBLES WORK DL OUT_DIR"""
import bisect, math, random, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t517_ring_origin as t  # noqa: E402
from t459_hands import page_info  # noqa: E402

SEED2 = 5171


def exact_false_alarm(ks):
    R, _, ex = t.null_stats(ks, None, None, 0); assert ex
    R = sorted(R); n = len(R)
    return sum((n - bisect.bisect_left(R, r - 1e-9)) / n < t.ALPHA for r in R) / n, n


def planted_power(PH, zodiac, rnd, tmp):
    hit = 0
    for _ in range(t.NCTL):
        f = Path(tmp) / "syn.txt"; t.write(PH, t.draw_starts(PH, zodiac, "plant", rnd), f)
        hit += t.score(t.parse(f, set(PH)), zodiac, rnd)["p"] < t.ALPHA
    return hit / t.NCTL


if __name__ == "__main__":
    dl, od = Path(sys.argv[4]), Path(sys.argv[5]); od.mkdir(parents=True, exist_ok=True); rnd = random.Random(SEED2)
    zl = dl / "ivtff/ZL3b-n.txt"; info = page_info(zl); zodiac = {p for p, v in info.items() if v["section"] == "Z"}
    P = t.parse(zl, set(info)); PZ = {p: P[p] for p in P if p in zodiac}; PH = {p: P[p] for p in P if p not in zodiac}
    fa, n = exact_false_alarm(t.contrib(t.build(PH, zodiac)))
    with tempfile.TemporaryDirectory() as tmp: pw = planted_power(PH, zodiac, rnd, tmp)
    ok = fa <= t.ALPHA and pw >= .9
    md = ["# T517b results (follow-up to a first-pass control miss; see plan.md Addendum A)\n", "## Control\n", "| Quantity | Value |", "|---|---:|",
          f"| Exact false-alarm share, held-out layout ({n} null combinations) | {fa:.4f} |", f"| Planted power, {t.NCTL} files, seed {SEED2} | {pw:.3f} |", f"\nPass: {'yes' if ok else 'NO'}\n"]
    print("\n".join(md), flush=True)
    if not ok:
        (od / "results_rerun.md").write_text("\n".join(md + ["Verdict: control-failed. Held-out rings not scored.", ""])); sys.exit(0)
    sz = t.score(PZ, zodiac, rnd); mu = (math.sin(math.radians(sz["mean"])), math.cos(math.radians(sz["mean"])))
    sh = t.score(PH, zodiac, rnd, mu); sa = t.score({**PZ, **PH}, zodiac, rnd); CZ, CH = t.build(PZ, zodiac), t.build(PH, zodiac)
    if sh["n"] < 3: v = "untestable"
    elif sh["p"] < .01: v = "favored"
    elif sh["p"] > .2: v = "refuted"
    else: v = "undecided"
    md += ["## Scores\n", "| Set | Clusters | Rings | R | Null mean R | p | Mean start |", "|---|---:|---:|---:|---:|---:|---|",
           f"| Zodiac (discovery, exploratory) | {sz['n']} | {sz['rings']} | {sz['R']:.3f} | {sz['nullR']:.3f} | {sz['p']:.5f} | {t.clk(sz['mean'])} |",
           f"| Non-zodiac (held-out, verdict) | {sh['n']} | {sh['rings']} | {sh['R']:.4f} | {sh['nullR']:.4f} | {sh['p']:.5f} | {t.clk(sh['mean'])} |",
           f"| Pooled (exploratory) | {sa['n']} | {sa['rings']} | {sa['R']:.3f} | {sa['nullR']:.3f} | {sa['p']:.5f} | {t.clk(sa['mean'])} |", "",
           f"Held-out secondary, same origin as the zodiac ({t.clk(sz['mean'])}): V {sh['V']:.4f} (null mean {sh['nullV']:.4f}), p {sh['pV']:.5f}.",
           f"Held-out null: {sh['combos']} combinations, exact. Zodiac null: {t.NMC} draws.\n"]
    md += ["## Exploratory: clock order within each ring\n"]; t.monotone(CH, md); t.monotone(CZ, md)
    md += [f"Verdict (rerun): {v}. Verdict under the original rule: control-failed.", ""]
    (od / "results_rerun.md").write_text("\n".join(md)); print("\n".join(md[-45:]))
