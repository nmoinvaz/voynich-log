"""T1778: match each model's per-glyph U against ZL3b and apply the rule.
Usage: python3.14 -B -s scripts/t1778_score.py"""
import concurrent.futures, hashlib, json, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1774_stat as T  # noqa: E402
import t1778_stat as S  # noqa: E402

ROOT = HERE.parent
OUT = ROOT / "results/t1778"
DECIDING = ("T213", "T333", "T486")


def score(run):
    path = ROOT / run["saved"] if run["same_as_saved"] else ROOT / f"results/t1774/texts/{run['model']}_{run['section']}.jsonl"
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == run["sha256"], path.name
    lines = [json.loads(x) for x in data.decode().splitlines()]
    return {str(s): S.per_glyph(lines, s) for s in T.STAT_SEEDS}


def verdict_of(match):
    """match: {model: {section: matched}} of the deciding models."""
    if any(match[m]["A"] and match[m]["B"] for m in ("T213", "T333")): return "supported"
    return "refuted" if not any(v for m in DECIDING for v in match[m].values()) else "undecided"


def main():
    gate = json.loads((OUT / "gate.json").read_text()); assert gate["passed"]
    gen = json.loads((ROOT / "results/t1774/gen.json").read_text())
    runs = [r for r in gen["runs"] if r["hashseed"] == 0 and r["model"] in (*DECIDING, "T335")]
    with concurrent.futures.ProcessPoolExecutor(2) as pool:
        scored = list(pool.map(score, runs))
    rows, match, per_seed = [], {}, {str(s): {} for s in T.STAT_SEEDS}
    for run, x in zip(runs, scored):
        m, L = run["model"], run["section"]
        med = S.median_of(list(x.values()))
        r = dict(model=m, section=L, sha256=run["sha256"], **med, seeds=x, **S.compare(med, gate["medians"][f"ZL {L}"], S.BARS["model"]))
        rows.append(r); match.setdefault(m, {})[L] = r["match"]
        for s, v in x.items():
            per_seed[s].setdefault(m, {})[L] = S.compare(v, gate["runs"][f"ZL {L}"][s], S.BARS["model"])["match"]
    res = dict(rows=rows, matched=match, verdict=verdict_of(match), verdict_by_seed={s: verdict_of(v) for s, v in per_seed.items()},
               matched_by_seed=per_seed)
    (OUT / "score.json").write_text(json.dumps(res, indent=1) + "\n")
    mark = lambda good: "" if good else " ✗"
    md = ["# T1778 scores", "", "Medians of five statistic seeds. ✗ marks a value that misses its bar.",
          "Bars: rho >= .6; J >= .5; at least 5 shared glyphs.", "",
          "| model | section | shared | rho | J | J, own sets | below the space: model | below: ZL3b | matching seeds | matches |",
          "|---|---|---:|---:|---:|---:|---|---|---:|---|"]
    for r in rows:
        m, L = r["model"], r["section"]
        md.append(f"| {m}{'' if m in DECIDING else ' (not deciding)'} | {L} | {r['shared']}{mark(r['shared'] >= 5)} | "
                  f"{r['rho']:.2f}{mark(r['rho'] >= .6)} | {r['J']:.2f}{mark(r['J'] >= .5)} | {r['J_own_sets']:.2f} | "
                  f"{' '.join(r['below']) or '-'} | {' '.join(r['ref_below']) or '-'} | "
                  f"{sum(per_seed[s][m][L] for s in per_seed)} of 5 | {'yes' if r['match'] else 'no'} |")
    md += ["", f"Verdict: **{res['verdict']}**. At each statistic seed alone: " +
           ", ".join(f"{s} {v}" for s, v in res["verdict_by_seed"].items()) + "."]
    models = list(match)
    md += ["", "## U_g per glyph", "", "- marks a glyph with fewer than 1,500 triples.", "",
           "| section | glyph | ZL3b | " + " | ".join(models) + " |", "|---|---|---:|" + "---:|" * len(models)]
    for L in "AB":
        z = gate["medians"][f"ZL {L}"]
        mine = {r["model"]: r for r in rows if r["section"] == L}
        glyphs = sorted(set(z["U"]).union(*(r["U"] for r in mine.values())), key=lambda g: (g not in z["U"], z["U"].get(g, 0), g))
        for name, key in [("space", None), *((g, g) for g in glyphs)]:
            vals = [t["u_space"] if key is None else t["U"].get(key) for t in (z, *(mine[m] for m in models))]
            md.append(f"| {L} | {name} | " + " | ".join("-" if v is None else f"{v:.4f}" for v in vals) + " |")
    (OUT / "score.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
