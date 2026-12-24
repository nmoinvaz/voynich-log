"""Score the manuscript in the languages that passed the gate; see results/t1784/plan.md."""
import collections, json
import t1784_lib as L
from t1784_lib import T


def assignments(solver, model, lines, p):
    """The 30 commonest keyed families of the odd-folio fit, unverified."""
    fit = [(f, l) for f, l in lines if T.odd(f)]
    res = [j.result() for j in solver.submit(model, fit, p)]
    key = res[L.best(res)]["key"]
    count = collections.Counter(w for _, l in fit for w in l)
    return [{"family": "".join(w), "rank": k + 1, "tokens_in_fit": count[w], "word": model.words[key[w]],
             "agree": sum(r["key"][w] == key[w] for r in res)} for k, w in enumerate(T.families(fit)[:30])]


def main():
    gate = json.loads((L.OUT / "gate.json").read_text())
    assert gate["inputs"] == T.hashes()
    passing = [x for x in T.LANGS if gate["languages"][x]["pass"]]
    assert passing, "no language passed the gate: the manuscript is not scored"
    win = gate["params"]
    p = (win["lambda"], win["moves"], win["t0"], win["t1"])
    solver = L.Solver()
    L.self_test(solver)
    out = {"inputs": T.hashes(), "params": win, "languages": {}}
    md, models = ["# T1784 scores", ""], {}
    for lang in passing:
        model = models[lang] = L.Model(lang, solver.tmp.name)
        for sec in T.SECTIONS:
            _, finish = L.compare(solver, model, T.voynich(sec), p, f"1784-shuffle-{sec}")
            res = finish()
            out["languages"].setdefault(lang, {})[sec] = res
            md += [f"## {lang}, Currier {sec}: above every comparison by more than the spread: "
                   f"{'yes' if res['beats_all'] else 'no'}; above its best shuffle: "
                   f"{'yes' if res['above_shuffles'] else 'no'}", "", *L.tables(res), ""]
            print(lang, sec, res["beats_all"], res["above_shuffles"], flush=True)
    cells = [(lang, sec, res) for lang, secs in out["languages"].items() for sec, res in secs.items()]
    if any(r["beats_all"] for _, _, r in cells): verdict = "supported"
    elif not any(r["above_shuffles"] for _, _, r in cells): verdict = "refuted"
    else: verdict = "undecided"
    out["verdict"] = verdict
    md.insert(2, f"Verdict: **{verdict}**.\n")
    lang, sec, _ = max(cells, key=lambda c: min(m["d"] - m["spread"] for m in c[2]["margins"].values()))
    rows = assignments(solver, models[lang], T.voynich(sec), p)
    out["assignments"] = {"language": lang, "section": sec, "rows": rows}
    md += [f"## The 30 commonest families, {lang}, Currier {sec}: unverified", "",
           "| rank | family | tokens in the odd folios | word | restarts agreeing of 8 |", "|---:|---|---:|---|---:|"]
    md += [f"| {r['rank']} | {r['family']} | {r['tokens_in_fit']:,} | {r['word']} | {r['agree']} |" for r in rows]
    (L.OUT / "score.json").write_text(json.dumps(out, indent=1) + "\n")
    (L.OUT / "score.md").write_text("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
