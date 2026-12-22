"""T720 tables. Usage: t720_report.py RESULTS_DIR gate | score
gate: reads gate6_*/gate10_* rows, writes gate.json and gate_table.md. score: reads gate.json, real_*.json, beside_*.json; writes score_tables.md, verdict.json."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
R = Path(sys.argv[1]); mode = sys.argv[2]
GROUPS = ["1", "2", "3", "5", "A-1"]; READ = ["ZL3b", "IT2a"]; VH = ["1", "2", "3"]
CELLS = ["1A", "2B", "3A", "3B", "5B", "A-1A"]; VCELL = {"1": "1A", "2": "2B", "3": "3B"}


def pct95(xs):
    s = sorted(xs); pos = .95 * (len(s) - 1); lo = int(pos)
    return s[lo] if lo + 1 >= len(s) else s[lo] + (pos - lo) * (s[lo + 1] - s[lo])


def rows(name):
    f = R / name
    return [json.loads(x) for x in f.read_text().splitlines()] if f.exists() else []


def gate():
    out = {}; md6 = ["| Reading | Hand | Lines | frac half / full | Peak bar | Half present | Full present (E1) | z0 bar | Half present (z0) | Full present (z0, E1) | Gate (rule) | Gate E1 |", "|---|---|---:|---|---:|---:|---:|---:|---:|---:|---|---|"]
    for rd in READ:
        for g in GROUPS:
            n, h, f = (rows(f"gate6_{rd}_{g}_{k}.jsonl") for k in ("neg", "half", "full"))
            if not n: continue
            bar, barz = pct95([r["peak"] for r in n]), pct95([r["z0"] for r in n])
            c = lambda x, key, b: sum(r[key] > b for r in x)
            rec = dict(bar=bar, bar_z0=barz, half=c(h, "peak", bar), full=c(f, "peak", bar), half_z0=c(h, "z0", barz), full_z0=c(f, "z0", barz), runs=(len(n), len(h), len(f)),
                       frac=(h[0]["frac"], f[0]["frac"]), added=(h[0]["cal_added"], f[0]["cal_added"]), mean_peak=[sum(r["peak"] for r in x) / len(x) for x in (n, h, f)],
                       mean_z0=[sum(r["z0"] for r in x) / len(x) for x in (n, h, f)], lines=n[0]["lines"])
            rec["pass"] = rec["half"] >= 16; rec["pass_E1"] = rec["full"] >= 16; rec["pass_z0"] = rec["half_z0"] >= 16; rec["pass_E1_z0"] = rec["full_z0"] >= 16
            out[f"6_{rd}_{g}"] = rec
            md6.append(f"| {rd} | {g} | {rec['lines']} | {rec['frac'][0]:.3f} / {rec['frac'][1]:.3f} | {bar:+.3f} | {rec['half']} | {rec['full']} | {barz:.2f} | {rec['half_z0']} | {rec['full_z0']} | "
                       f"{'testable' if rec['pass'] else 'untestable'} | {'testable' if rec['pass_E1'] else 'untestable'} |")
    md10 = ["| Reading | Cell | Words | q | Base mean | Bar | Half-plant mean | Half present | Gate (rule) |", "|---|---|---:|---:|---:|---:|---:|---:|---|"]
    for rd in READ:
        for c in CELLS:
            x = rows(f"gate10_{rd}_{c}.jsonl")
            if "note" in x[0]: out[f"10_{rd}_{c}"] = dict(gated=False, words=x[0]["words"]); md10.append(f"| {rd} | {c} | {x[0]['words']} | - | - | - | - | - | untestable (under 151 words) |"); continue
            b = [r["base"] for r in x]; hv = [r["half"] for r in x]; bar = pct95(b)
            rec = dict(gated=True, words=x[0]["words"], q=x[0]["q"], bar=bar, half=sum(v > bar for v in hv), base_mean=sum(b) / len(b), half_mean=sum(hv) / len(hv), runs=len(x))
            rec["pass"] = rec["half"] >= 16; out[f"10_{rd}_{c}"] = rec
            md10.append(f"| {rd} | {c} | {rec['words']} | {rec['q']:.3f} | {rec['base_mean']:.4f} | {bar:.4f} | {rec['half_mean']:.4f} | {rec['half']} | {'testable' if rec['pass'] else 'untestable'} |")
    (R / "gate.json").write_text(json.dumps(out, indent=1))
    txt = ("### Item 6 (20 runs per hand, reading and kind)\n\n" + "\n".join(md6) + "\n\n" if len(md6) > 2 else "### Item 6: not gated (pooled calibration failed the rule's check)\n\n") + "### Item 10 (20 runs per cell)\n\n" + "\n".join(md10) + "\n"
    (R / "gate_table.md").write_text(txt); print(txt)
    for k, v in out.items():
        if k.startswith("6_"): print(f"- {k}: mean peak (unplanted, half, full) " + " / ".join(f"{x:+.3f}" for x in v["mean_peak"]) + "; mean z0 " + " / ".join(f"{x:.1f}" for x in v["mean_z0"]))


def verdict(present, testable):
    t = [h for h in VH if testable.get(h)]
    if len(t) < 2: return "untestable"
    p = [h for h in t if present[h]]
    if len(p) == len(t): return "shared"
    if len(p) == 1: return "one hand's"
    return "mixed (absent in all testable hands)" if not p else "mixed"


def score():
    G = json.loads((R / "gate.json").read_text()); V = {}; md = []
    for rd in READ:
        s10 = json.loads((R / f"real_10_{rd}.json").read_text()); md.append(f"\n## {rd}\n")
        V[f"{rd}_6"] = "control-failed (pooled calibration outside 10%; not gated, not scored)"; md.append("Item 6: not gated and not scored; the pooled calibration failed the rule's check (see plan.md).\n")
        md += ["Item 10: value per cell, `windows` on the cell's layout text. Present = above the 95th percentile of the cell's 20 within-word-shuffled bases. T692's call: min over layouts >= .777.\n",
               "| Cell | Words | Value | Scaled bar | Present | Half-plant detection | Gate (rule) | In verdict | Hand value min over layouts (T692) | T692 pooled-bar call |", "|---|---:|---:|---:|---|---:|---|---|---:|---|"]
        pres10, test10 = {}, {}
        for c in CELLS:
            k = G[f"10_{rd}_{c}"]; g, lg = {"1A": ("1", "A"), "2B": ("2", "B"), "3A": ("3", "A"), "3B": ("3", "B"), "5B": ("5", "B"), "A-1A": ("A-1", "A")}[c]
            if not k["gated"]: md.append(f"| {c} | {k['words']} | - | - | - | - | untestable | - | - | - |"); continue
            v = s10[g]["layouts"][lg]["value"]; p = v > k["bar"]
            for h, cc in VCELL.items():
                if cc == c: pres10[h] = p; test10[h] = k["pass"]
            md.append(f"| {c} | {k['words']} | {v:.4f} | {k['bar']:.4f} | {'yes' if p else 'no'} | {k['half']} / 20 | {'testable' if k['pass'] else 'untestable'} | {'yes' if c in VCELL.values() else 'descriptive'} | {s10[g]['value']:.3f} | {'yes' if s10[g]['positive'] else 'no'} |")
        V[f"{rd}_10"] = verdict(pres10, test10)
        md.append(f"\nItem 10 verdict (rule): **{V[rd + '_10']}**.\n")
    (R / "verdict.json").write_text(json.dumps(V, indent=1)); (R / "score_tables.md").write_text("\n".join(md)); print("\n".join(md)); print(V)


gate() if mode == "gate" else score()
