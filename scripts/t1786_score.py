"""Score the manuscript in the languages that passed the gate; see results/t1786/plan.md."""
import json
import t1786_lib as B
from t1786_lib import L, T
from t1784_score import assignments

WARNING = ("Unverified. The objective prefers wrong keys: the solver rewards keys other than a planted one, and recovered "
           "only part of planted texts. No passage is translated.")


def main():
    gate = json.loads((B.OUT / "gate.json").read_text())
    assert gate["inputs"] == T.hashes()
    passing = [x for x in T.LANGS if gate["languages"][x]["pass"]]
    assert passing, "no language passed the gate: the manuscript is not scored"
    solver, p = L.Solver(), B.params()
    B.self_test(solver)
    out = {"inputs": T.hashes(), "params": p, "languages": {}}
    md, models = ["# T1786 scores", ""], {}
    for lang in passing:
        model = models[lang] = L.Model(lang, solver.tmp.name)
        for sec in T.SECTIONS:
            res = B.compare(solver, model, T.voynich(sec), p, f"1784-shuffle-{sec}")()
            out["languages"].setdefault(lang, {})[sec] = res
            md += [f"## {lang}, Currier {sec}: above every comparison by more than the spread: "
                   f"{'yes' if res['beats_all'] else 'no'}; above its best shuffle: "
                   f"{'yes' if res['above_shuffles'] else 'no'}", "", *B.tables(res), ""]
            print(lang, sec, res["beats_all"], res["above_shuffles"], flush=True)
    cells = [(lang, sec, res) for lang, secs in out["languages"].items() for sec, res in secs.items()]
    if any(r["beats_all"] for _, _, r in cells): verdict = "supported"
    elif not any(r["above_shuffles"] for _, _, r in cells): verdict = "refuted"
    else: verdict = "undecided"
    out["verdict"] = verdict
    md.insert(2, f"Verdict: **{verdict}**.\n")
    lang, sec, _ = max(cells, key=lambda c: min(m["d"] - m["spread"] for m in c[2]["margins"].values()))
    rows = assignments(solver, models[lang], T.voynich(sec), p)
    out["assignments"] = {"language": lang, "section": sec, "warning": WARNING, "rows": rows}
    md += [f"## The 30 commonest families, {lang}, Currier {sec}: unverified", "", WARNING, "",
           "| rank | family | tokens in the odd folios | word (unverified) | restarts agreeing of 8 |",
           "|---:|---|---:|---|---:|"]
    md += [f"| {r['rank']} | {r['family']} | {r['tokens_in_fit']:,} | {r['word']} | {r['agree']} |" for r in rows]
    (B.OUT / "score.json").write_text(json.dumps(out, indent=1) + "\n")
    (B.OUT / "score.md").write_text("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
