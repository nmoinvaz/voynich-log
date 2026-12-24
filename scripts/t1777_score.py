"""Solve the Voynich and the no-plaintext texts against each language that passed the gate; see results/t1777/plan.md."""
import json
import t1777_lib as T


def assignments(solver, model, lines, p):
    """The 30 commonest families, their word at the best-objective full fit, and how many restarts agree."""
    res = [j.result() for j in solver.submit(model, lines, p)]
    key = res[T.best(res)]["key"]
    word = lambda k: model.words[k] if k < T.KNOWN else "OTHER"
    count = {}
    for _, l in lines:
        for w in l: count[w] = count.get(w, 0) + 1
    return [{"family": " ".join(w), "tokens": count[w], "word": word(key[w]), "agree": sum(r["key"][w] == key[w] for r in res)}
            for w in T.families(lines)[:30]]


def main():
    T.self_test()
    control = json.loads((T.OUT / "control.json").read_text())
    assert control["inputs"] == T.hashes()
    win = control["params"]
    p = (win["lambda"], win["moves"], win["t0"], win["t1"])
    solver = T.Solver()
    out = {"inputs": T.hashes(), "params": win, "arms": {}}
    md = ["# T1777 scores", ""]
    models = {}
    deciding = any(control["arms"]["words"][lang]["pass"] for lang in T.LANGS)
    for arm in T.ARMS if deciding else ():
        for lang in T.LANGS:
            if not control["arms"][arm][lang]["pass"]:
                md += [f"## {arm}, {lang}: not scored, control failed", ""]
                continue
            model = models[arm, lang] = T.Model(lang, arm, solver.tmp.name)
            for sec in T.SECTIONS:
                _, finish = T.compare(solver, model, T.voynich(sec), p, f"1777-shuffle-{sec}")
                res = finish()
                out["arms"].setdefault(arm, {}).setdefault(lang, {})[sec] = res
                md += [f"## {arm}, {lang}, Currier {sec}: beats every comparison: {'yes' if res['beats_all'] else 'no'}; "
                       f"held-out S above all 5 shuffles: {'yes' if res['held_above_shuffles'] else 'no'}", "", *T.tables(res), ""]
                print(arm, lang, sec, res["beats_all"], res["held_above_shuffles"], flush=True)
    words = out["arms"].get("words", {})
    cells = [(lang, sec, res) for lang, secs in words.items() for sec, res in secs.items()]
    if not cells: verdict = "control-failed"
    elif any(r["beats_all"] for _, _, r in cells): verdict = "supported"
    elif not any(r["held_above_shuffles"] for _, _, r in cells): verdict = "refuted"
    else: verdict = "undecided"
    out["verdict"] = verdict
    md.insert(2, f"Verdict (words arm): **{verdict}**.\n")
    if cells:
        lang, sec, _ = max(cells, key=lambda c: min(m["held"]["d"] for m in c[2]["margins"].values()))
        rows = assignments(solver, models["words", lang], T.voynich(sec), p)
        out["assignments"] = {"language": lang, "section": sec, "rows": rows}
        md += [f"## The 30 commonest families, {lang}, Currier {sec}: unverified", "",
               "| family | tokens | word | restarts agreeing of 8 |", "|---|---:|---|---:|"]
        md += [f"| {r['family']} | {r['tokens']:,} | {r['word']} | {r['agree']} |" for r in rows]
    (T.OUT / "score.json").write_text(json.dumps(out, indent=1) + "\n")
    (T.OUT / "score.md").write_text("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
