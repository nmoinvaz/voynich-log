"""T464 controls C1-C3, run before any label slot is filled. Reads the calibration (calib_*.json) and freezes the setting
into frozen.json. Usage: t464_controls.py REPO BIBLES WORK DL OUT_DIR"""
import glob, json, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
import t464_lib as L  # noqa: E402
from t464_calib import measure, targets  # noqa: E402

GATE = .03

def slots_of(loci, group):
    return [{"page": x["page"], "lens": [len(w) for w in x["words"]], "words": x["words"], "sec": x["sec"], "typ": x["typ"]}
            for x in loci if x["ok"] and L.GROUPS[group](x["typ"])]

def setup_gen(frozen, words, run_lines):
    st = dict(frozen["setting"]); top_n, tokw = st.pop("top_n"), st.pop("tokw")
    return L.Tables(words, top_n=top_n, tokw=tokw), L.CanFollow(run_lines), st

if __name__ == "__main__":
    repo, dl, out = Path(sys.argv[1]), Path(sys.argv[4]), Path(sys.argv[5]); out.mkdir(parents=True, exist_ok=True)
    vx.setup(repo, dl)
    loci = L.load(dl / "ivtff/ZL3b-n.txt"); run = [x for x in loci if x["typ"][0] == "P" and x["ok"]]
    words = [w for x in run for w in x["words"]]
    rows = []
    for f in sorted(glob.glob(str(out / "calib_*.json"))): rows += json.load(open(f))["rows"]
    rows.sort(key=lambda r: r["maxdev"]); tgt = json.load(open(sorted(glob.glob(str(out / "calib_*.json")))[0]))["target"]
    best = rows[0]; frozen = {"setting": best["setting"], "calib_maxdev": best["maxdev"], "calib_stats": best["stats"], "target": tgt}
    json.dump(frozen, open(out / "frozen.json", "w"), indent=1)
    tab, cf, st = setup_gen(frozen, words, [x["words"] for x in run])
    lines = ["# T464 controls", "", f"Calibration: {len(rows)} random settings of the undocumented knobs, scored on running text only; best max deviation {best['maxdev']:.3f}.", "",
             f"Frozen setting: `{json.dumps(best['setting'])}`", ""]
    # C1
    names = ["whole-text type share", "token share", "300-word page type share", "860 random words type share"]
    res = []; adj = []; inv = []
    for seed in range(20):
        g = L.Gen(tab, cf, random.Random(100 + seed), **st)
        ls = g.text(2200); ws = ["".join(w) for l in ls for w in l][:10832]
        res.append(measure(ws, random.Random(seed))); inv.append(sum(w in tab.vocab for w in ws) / len(ws))
        adj.append(sum(a == b for a, b in zip(ws, ws[1:])))
    m = [statistics.mean(r[j] for r in res) for j in range(4)]
    c1 = all(abs(a - b) <= GATE for a, b in zip(m, tgt))
    lines += ["## C1 positive: unconstrained running text vs `vx.timm()` (10,832 words)", "", "| Measure | Saved Timm text | Reimplementation (mean of 20; min-max) | dev | gate .03 |", "|---|---:|---:|---:|---|"]
    for j, n in enumerate(names):
        lo, hi = min(r[j] for r in res), max(r[j] for r in res)
        lines.append(f"| {n} | {tgt[j]:.3f} | {m[j]:.3f} ({lo:.3f}-{hi:.3f}) | {m[j] - tgt[j]:+.3f} | {'pass' if abs(m[j] - tgt[j]) <= GATE else 'FAIL'} |")
    tw = vx.timm()
    lines += ["", f"Not gated: share of tokens in the ZL vocabulary {statistics.mean(inv):.2f} (header says 0.70); adjacent repeated words {statistics.mean(adj):.0f} (saved text {sum(a == b for a, b in zip(tw, tw[1:]))}).", f"**C1 {'passed' if c1 else 'FAILED'}.**", ""]
    # C2
    c2 = None
    if c1:
        rslots = slots_of(loci, "run"); real_w = ["".join(w) for s in rslots for w in s["words"]]
        real_r = statistics.mean(L.hapax(random.Random(i).sample(real_w, 860))["type"] for i in range(200))
        real_all = L.hapax(real_w)["type"]
        fills = []
        for seed in range(5):
            g = L.Gen(tab, cf, random.Random(200 + seed), **dict(st, force_len=True))
            f = g.fill(rslots); ws = ["".join(w) for ws_ in f for w in ws_]
            fills.append((L.hapax(ws)["type"], statistics.mean(L.hapax(random.Random(i).sample(ws, 860))["type"] for i in range(100))))
        fa, fr = statistics.mean(x[0] for x in fills), statistics.mean(x[1] for x in fills)
        c2 = abs(fr - real_r) <= GATE
        lines += ["## C2 specificity: generator filling every real running-text line (real word lengths forced)", "", "| Measure | Real running text | Generator (mean of 5) | dev | gate |", "|---|---:|---:|---:|---|",
                  f"| 860 random words type share | {real_r:.3f} | {fr:.3f} | {fr - real_r:+.3f} | {'pass' if c2 else 'FAIL'} |",
                  f"| whole book type share ({len(real_w)} words) | {real_all:.3f} | {fa:.3f} | {fa - real_all:+.3f} | reported |", "", f"**C2 {'passed' if c2 else 'FAILED'}.**", ""]
    # C3
    real_w = ["".join(w) for x in run for w in x["words"]]
    sh = [L.hapax(random.Random(i).sample(real_w, 860))["type"] for i in range(500)]
    lines += ["## C3 spread of a random 860-word draw of real running text", "", f"mean {statistics.mean(sh):.3f}, sd {statistics.stdev(sh):.4f}, 2.5-97.5%: {sorted(sh)[12]:.3f}-{sorted(sh)[487]:.3f}", ""]
    ok = c1 and bool(c2)
    lines += [f"**Controls {'passed: label slots may be scored.' if ok else 'FAILED: label slots are not scored.'}**"]
    (out / "controls.md").write_text("\n".join(lines) + "\n"); print("\n".join(lines))
    json.dump({"c1": c1, "c2": c2, "ok": ok}, open(out / "controls.json", "w"))
