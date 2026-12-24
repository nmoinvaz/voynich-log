"""Planted positive control (gate) and power forecast; see results/t1777/plan.md. Solves no manuscript text."""
import collections, json
import t1777_lib as T

SEEDS = (1, 2, 3)


def rank_match(model, cipher, truth):
    """Recovery of the k-th family read as the k-th word, with no solve."""
    fams = T.families(cipher)
    return T.recovery(model, cipher, truth, {w: min(k, T.KNOWN) for k, w in enumerate(fams)})[0]


def main():
    T.self_test()
    win = json.loads((T.OUT / "tune.json").read_text())["winner"]
    p = (win["lambda"], win["moves"], win["t0"], win["t1"])
    solver, gl = T.Solver(), T.chain()
    out = {"inputs": T.hashes(), "params": win, "first_glyphs": gl[1], "arms": {}}
    md = ["# T1777 positive control", "", "## Gate", "",
          "| arm | language | seed | recovery | rank match | known tokens | word types | best-objective S | pass |",
          "|---|---|---:|---:|---:|---:|---:|---:|---|"]
    forecast = ["## Power forecast (not deciding)", ""]
    for arm in T.ARMS:
        for lang in T.LANGS:
            model = T.Model(lang, arm, solver.tmp.name)
            seeds = []
            data = {s: T.planted(model, s, gl) for s in SEEDS}
            jobs = {s: solver.submit(model, data[s][0], p) for s in SEEDS}
            for s in SEEDS:
                cipher, truth = data[s]
                res = [j.result() for j in jobs[s]]
                key = res[T.best(res)]["key"]
                rec, known = T.recovery(model, cipher, truth, key)
                seeds.append({"seed": s, "recovery": rec, "rank_match": rank_match(model, cipher, truth), "known_share": known,
                              "types": len(set(truth)), "S": T.measure(model, cipher, key)["S"],
                              "recovery_by_restart": [T.recovery(model, cipher, truth, r["key"])[0] for r in res]})
            ok = all(x["recovery"] >= T.BAR for x in seeds)
            for x in seeds:
                md.append(f"| {arm} | {lang} | {x['seed']} | {x['recovery']:.3f} | {x['rank_match']:.3f} | {x['known_share']:.0%} | "
                          f"{x['types']:,} | {x['S']:.4f} | {'yes' if x['recovery'] >= T.BAR else 'no'} |")
            _, finish = T.compare(solver, model, data[1][0], p, "1777-forecast")
            res = finish()
            out["arms"].setdefault(arm, {})[lang] = {"train_tokens": model.train_tokens, "other_share": model.other,
                                                     "seeds": seeds, "pass": ok, "forecast": res}
            forecast += [f"### {arm}, {lang}: planted text would pass supported: {'yes' if res['beats_all'] else 'no'}; "
                         f"held-out S above all its shuffles: {'yes' if res['held_above_shuffles'] else 'no'}", "",
                         *T.tables(res), ""]
            print(arm, lang, "pass" if ok else "fail", [round(x["recovery"], 3) for x in seeds], res["beats_all"],
                  res["held_above_shuffles"], flush=True)
    md += ["", "Bar: recovery at least .40 in all 3 seeds.", ""]
    for arm in T.ARMS:
        md.append(f"* {arm}: passing languages: {', '.join(x for x in T.LANGS if out['arms'][arm][x]['pass']) or 'none'}.")
    md.append("")
    (T.OUT / "control.json").write_text(json.dumps(out, indent=1) + "\n")
    (T.OUT / "control.md").write_text("\n".join(md + forecast))


if __name__ == "__main__":
    main()
