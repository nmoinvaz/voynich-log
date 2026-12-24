"""T1774: score each model's text with the frozen statistic and apply the rule.
Usage: python3.14 -B -s scripts/t1774_score.py"""
import concurrent.futures, hashlib, json, statistics as st, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1774_stat as T  # noqa: E402

ROOT = HERE.parent
OUT = ROOT / "results/t1774"


def passes(S, u, eligible, cv, ref):
    return dict(S=S is not None and S >= .25, eligible=eligible >= 5, u_space=u is not None and ref / 2 <= u <= 2 * ref, cv=cv <= .40)


def verdict_of(ok):
    """ok: {model: {section: passed}}."""
    if any(all(x.values()) for x in ok.values()): return "supported"
    return "refuted" if not any(v for x in ok.values() for v in x.values()) else "undecided"


def score(run):
    path = ROOT / run["saved"] if run["same_as_saved"] else OUT / f"texts/{run['model']}_{run['section']}.jsonl"
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == run["sha256"], path.name
    lines = [json.loads(x) for x in data.decode().splitlines()]
    return {str(s): T.measure(lines, s) for s in T.STAT_SEEDS}


def main():
    gate = json.loads((OUT / "gate.json").read_text()); assert gate["passed"]
    gen = json.loads((OUT / "gen.json").read_text())
    assert not gen["appended"] and not any(r["exit"] for r in gen["runs"])
    by = {}
    for r in gen["runs"]: by.setdefault((r["model"], r["section"]), set()).add(r["sha256"])
    assert all(len(v) == 1 for v in by.values())
    runs = [r for r in gen["runs"] if r["hashseed"] == 0]
    with concurrent.futures.ProcessPoolExecutor(2) as pool:
        scored = list(pool.map(score, runs))
    ref, rows, ok, per_seed = gate["ref"], [], {}, {str(s): {} for s in T.STAT_SEEDS}
    for run, x in zip(runs, scored):
        m, L = run["model"], run["section"]
        S = [v["S"] for v in x.values()]; u = [v["u_space"] for v in x.values()]; one = x["1774"]
        row = dict(model=m, section=L, S=st.median(S), u_space=st.median(u), ratio=st.median(u) / ref[L],
                   eligible=one["eligible"], below=[v["below"] for v in x.values()], cv=one["cv"], words=one["words"],
                   median_glyph_u=st.median(v["median_glyph_u"] for v in x.values()), S_seeds=S, u_seeds=u)
        row["tests"] = passes(row["S"], row["u_space"], row["eligible"], row["cv"], ref[L])
        rows.append(row); ok.setdefault(m, {})[L] = all(row["tests"].values())
        for s, v in x.items():
            per_seed[s].setdefault(m, {})[L] = all(passes(v["S"], v["u_space"], v["eligible"], v["cv"], ref[L]).values())
    res = dict(ref=ref, rows=rows, passed=ok, verdict=verdict_of(ok), verdict_by_seed={s: verdict_of(v) for s, v in per_seed.items()},
               passed_by_seed=per_seed)
    (OUT / "score.json").write_text(json.dumps(res, indent=1) + "\n")
    mark = lambda good: "" if good else " ✗"
    md = ["# T1774 scores", "",
          "Medians of five statistic seeds. ✗ marks a value that misses its bar.",
          "Bars: S >= .25; at least 5 eligible glyphs; U_space between half and twice ZL3b's; cv <= .40.", "",
          "| model | section | S | eligible | U_space | U_space / ZL3b | cv | words | passes |", "|---|---|---:|---:|---:|---:|---:|---:|---|"]
    for lg in "AB":
        z = gate["runs"][f"ZL {lg}"]
        md.append(f"| Voynich ZL3b | {lg} | {st.median(v['S'] for v in z.values()):.2f} | {z['1774']['eligible']} | {ref[lg]:.4f} | 1.00 | "
                  f"{z['1774']['cv']:.2f} | {z['1774']['words']:,} | - |")
    for r in rows:
        t = r["tests"]
        md.append(f"| {r['model']} | {r['section']} | {r['S']:.2f}{mark(t['S'])} | {r['eligible']}{mark(t['eligible'])} | "
                  f"{r['u_space']:.4f}{mark(t['u_space'])} | {r['ratio']:.2f} | {r['cv']:.2f}{mark(t['cv'])} | {r['words']:,} | "
                  f"{'yes' if all(t.values()) else 'no'} |")
    md += ["", f"Verdict: **{res['verdict']}**. At each statistic seed alone: " +
           ", ".join(f"{s} {v}" for s, v in res["verdict_by_seed"].items()) + "."]
    (OUT / "score.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
