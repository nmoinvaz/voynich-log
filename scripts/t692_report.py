"""T692 report tables. Usage: t692_report.py RESULTS_DIR gate|score
gate: writes gate.json and prints the gate table (markdown). score: prints per-item tables and verdicts, writes verdict.json."""
import json, sys
from pathlib import Path
R = Path(sys.argv[1]); mode = sys.argv[2]
GROUPS = ["1", "2", "3", "5", "A-1"]; READ = ["ZL3b", "IT2a"]


def rows(rd, g, k):
    f = R / "gate" / f"gate_{rd}_{g}_{k}.jsonl"
    return [json.loads(x) for x in f.read_text().splitlines()] if f.exists() else []


def gate():
    out = {}; md = ["| Reading | Hand | Lines | Plant frac half / full | Added peak half / full | Detected half of 20 | Detected full of 20 (E1) | False of 20 | Gate (rule) | Gate E1 |", "|---|---|---:|---|---|---:|---:|---:|---|---|"]
    for rd in READ:
        for g in GROUPS:
            n, h, f = rows(rd, g, "neg"), rows(rd, g, "half"), rows(rd, g, "full")
            if len(n) and "note" in n[0]:
                out[f"{rd}_{g}"] = dict(gated=False); md.append(f"| {rd} | {g} | {n[0]['lines']} | - | - | - | - | - | untestable (under 50 lines) | untestable |"); continue
            d = lambda x: sum(r["pos"] for r in x); fa = d(n)
            rec = dict(gated=True, half=d(h), full=d(f), false=fa, runs=(len(n), len(h), len(f)), frac=(h[0]["frac"], f[0]["frac"]), added=(h[0]["cal_added"], f[0]["cal_added"]),
                       mean_peak=[sum(r["peak"] for r in x) / len(x) for x in (n, h, f)], mean_z0=[sum(r["z0"] for r in x) / len(x) for x in (n, h, f)])
            rec["pass"] = rec["half"] >= 16 and fa <= 2; rec["pass_E1"] = rec["full"] >= 16 and fa <= 2; out[f"{rd}_{g}"] = rec
            md.append(f"| {rd} | {g} | {n[0]['lines']} | {rec['frac'][0]:.3f} / {rec['frac'][1]:.3f} | {rec['added'][0]:+.4f} / {rec['added'][1]:+.4f} | {rec['half']} | {rec['full']} | {fa} | {'testable' if rec['pass'] else 'untestable'} | {'testable' if rec['pass_E1'] else 'untestable'} |")
    (R / "gate.json").write_text(json.dumps(out, indent=1)); print("\n".join(md))
    print("\nMean peak / z0 of the 20 runs (unplanted, half, full):")
    for k, v in out.items():
        if v["gated"]: print(f"- {k}: peak " + " / ".join(f"{x:+.3f}" for x in v["mean_peak"]) + "; z0 " + " / ".join(f"{x:.1f}" for x in v["mean_z0"]))


def verdict(pos, testable):
    t = [g for g in GROUPS if testable.get(g)]
    if len(t) < 2: return "untestable"
    p = [g for g in t if pos[g]]
    return "shared" if len(p) == len(t) else "one hand's" if len(p) == 1 else "mixed"


def score():
    G = json.loads((R / "gate.json").read_text()); V = {}
    for rd in READ:
        s6 = json.loads((R / f"score_6_{rd}.json").read_text()); s10 = json.loads((R / f"score_10_{rd}.json").read_text())
        print(f"\n### {rd}\n\nItem 6 (positive: peak >= .05 and z0 >= 4)\n")
        print("| Hand | Lines | Pairs | O/E d=0 | Peak | Peak 95% (pages, descriptive) | z0 | Positive | Gate (rule) | Gate E1 |\n|---|---:|---:|---:|---:|---|---:|---|---|---|")
        for g in ["all"] + GROUPS:
            x = s6[g]; gt = G.get(f"{rd}_{g}", {})
            print(f"| {g} | {x['lines']} | {x['n']} | {x['oe0']:.3f} | {x['peak']:+.3f} | [{x['boot_lo']:+.3f}, {x['boot_hi']:+.3f}] | {x['z0']:.1f} | {'yes' if x['positive'] else 'no'} | "
                  + ("-" if g == "all" else "pass" if gt.get("pass") else "fail") + " | " + ("-" if g == "all" else "pass" if gt.get("pass_E1") else "fail") + " |")
        pos = {g: s6[g]["positive"] for g in GROUPS}
        V[rd + "_6_rule"] = verdict(pos, {g: G.get(f"{rd}_{g}", {}).get("pass") for g in GROUPS})
        V[rd + "_6_E1"] = verdict(pos, {g: G.get(f"{rd}_{g}", {}).get("pass_E1") for g in GROUPS})
        print(f"\nItem 6 verdict, rule as written: {V[rd + '_6_rule']}; exploratory E1 gate: {V[rd + '_6_E1']}.\n")
        print("Item 10 (descriptive only; positive: value >= .777)\n")
        print("| Hand | Layouts: words, value | Hand value (min) | Bootstrap 95% (pages, descriptive) | Window SD | >= .777 |\n|---|---|---:|---|---:|---|")
        for g in ["all"] + GROUPS:
            x = s10[g]
            if x["value"] is None: print(f"| {g} | none with 151+ words | - | - | - | - |"); continue
            lay = "; ".join(f"{l}: {y['words']}, {y['value']:.3f}" for l, y in x["layouts"].items())
            lo = min(y["boot_lo"] for y in x["layouts"].values()); hi = min(y["boot_hi"] for y in x["layouts"].values())
            sd = max(y["window_sd"] for y in x["layouts"].values())
            print(f"| {g} | {lay} | {x['value']:.3f} | [{lo:.3f}, {hi:.3f}] | {sd:.3f} | {'yes' if x['positive'] else 'no'} |")
        V[rd + "_10_descriptive"] = {g: s10[g]["positive"] for g in GROUPS}
    (R / "verdict.json").write_text(json.dumps(V, indent=1)); print("\n", json.dumps(V))


gate() if mode == "gate" else score()
