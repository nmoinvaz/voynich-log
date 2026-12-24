"""Planted positive control and power forecast; see results/t1784/plan.md. Solves no manuscript text."""
import json
import t1784_lib as L
from t1784_lib import T

SEEDS = (1, 2, 3)


def main():
    solver, gl = L.Solver(), T.chain()
    L.self_test(solver)
    win = json.loads((L.OUT / "tune.json").read_text())["winner"]
    p = (win["lambda"], win["moves"], win["t0"], win["t1"])
    out = {"inputs": T.hashes(), "params": win, "languages": {}}
    md = ["# T1784 positive control", "",
          "| language | seed | recovery | rank key | above rank | planted H | highest no-plaintext H | recovery bar | "
          "rank bar | H bar |", "|---|---:|---:|---:|---:|---:|---|---|---|---|"]
    detail = []
    for lang in T.LANGS:
        model = L.Model(lang, solver.tmp.name)
        data = {s: L.planted(model, s, gl) for s in SEEDS}
        whole = {s: solver.submit(model, data[s][0], p) for s in SEEDS}
        seeds = []
        for s in SEEDS:
            cipher, truth = data[s]
            _, finish = L.compare(solver, model, cipher, p, f"1784-shuffle-{lang}-{s}")
            res = [j.result() for j in whole[s]]
            key = res[L.best(res)]["key"]
            rec, known = T.recovery(model, cipher, truth, key)
            rank = T.recovery(model, cipher, truth, L.rank_key(cipher))[0]
            cmp_ = finish()
            high = max(T.COMPARATORS, key=lambda x: cmp_["texts"][x]["H"])
            row = {"seed": s, "recovery": rec, "rank_recovery": rank, "known_share": known,
                   "recovery_by_restart": [T.recovery(model, cipher, truth, r["key"])[0] for r in res],
                   "bar_recovery": rec >= L.BAR, "bar_rank": rec - rank >= L.RANK_MARGIN, "bar_H": cmp_["above_all"],
                   "compare": cmp_}
            seeds.append(row)
            md.append(f"| {lang} | {s} | {rec:.3f} | {rank:.3f} | {rec - rank:+.3f} | {cmp_['texts']['V']['H']:+.4f} | "
                      f"{high} {cmp_['texts'][high]['H']:+.4f} | " + " | ".join(
                          "pass" if row[k] else "fail" for k in ("bar_recovery", "bar_rank", "bar_H")) + " |")
            detail += [f"## {lang}, seed {s} (V is the planted text)", "", *L.tables(cmp_), ""]
            print(lang, s, round(rec, 3), round(rank, 3), row["bar_recovery"], row["bar_rank"], row["bar_H"], flush=True)
        ok = all(x["bar_recovery"] and x["bar_rank"] and x["bar_H"] for x in seeds)
        out["languages"][lang] = {"vocab_share": model.vocab_share, "train_tokens": model.train_tokens,
                                  "seeds": seeds, "pass": ok}
    passing = [x for x in T.LANGS if out["languages"][x]["pass"]]
    md += ["", "Bars, in all 3 seeds: recovery at least .40, at least .05 above the rank key, planted H above every "
           "no-plaintext H.", "", f"Passing languages: {', '.join(passing) or 'none'}.", ""]
    (L.OUT / "gate.json").write_text(json.dumps(out, indent=1) + "\n")
    (L.OUT / "gate.md").write_text("\n".join(md + detail))


if __name__ == "__main__":
    main()
