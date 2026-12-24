"""Detection gate on planted text, seeds 4 to 6; see results/t1786/plan.md. Solves no manuscript text."""
import json
import t1786_lib as B
from t1786_lib import L, T


def main():
    solver, gl, p = L.Solver(), T.chain(), B.params()
    B.self_test(solver)
    out = {"inputs": T.hashes(), "params": p, "languages": {}}
    md = ["# T1786 positive control: detection", "",
          "| language | seed | planted H | highest no-plaintext H | smallest margin less spread | gate | "
          "200 refit | 200 same key | recovery (not gating) | rank key |", "|---|---:|---:|---|---:|---|---|---|---:|---:|"]
    detail = []
    for lang in T.LANGS:
        model = L.Model(lang, solver.tmp.name)
        data = {s: L.planted(model, s, gl) for s in B.SEEDS}
        whole = {s: solver.submit(model, data[s][0], p) for s in B.SEEDS}
        seeds = []
        for s in B.SEEDS:
            cipher, truth = data[s]
            finish = B.compare(solver, model, cipher, p, f"1784-shuffle-{lang}-{s}")
            res = [j.result() for j in whole[s]]
            rec = T.recovery(model, cipher, truth, res[L.best(res)]["key"])[0]
            rank = T.recovery(model, cipher, truth, L.rank_key(cipher))[0]
            cmp_ = finish()
            high = max(L.COMPARATORS, key=lambda x: cmp_["texts"][x]["H"])
            slack = min(m["d"] - m["spread"] for m in cmp_["margins"].values())
            seeds.append({"seed": s, "recovery": rec, "rank_recovery": rank, "pass": cmp_["beats_all"], "compare": cmp_})
            yes = lambda ok: "pass" if ok else "fail"
            md.append(f"| {lang} | {s} | {cmp_['texts']['V']['H']:+.4f} | {high} {cmp_['texts'][high]['H']:+.4f} | "
                      f"{slack:+.4f} | {yes(cmp_['beats_all'])} | {yes(cmp_['cut']['refit']['beats_all'])} | "
                      f"{yes(cmp_['cut']['same_key']['beats_all'])} | {rec:.3f} | {rank:.3f} |")
            detail += [f"## {lang}, seed {s} (V is the planted text)", "", *B.tables(cmp_), ""]
            print(lang, s, cmp_["beats_all"], round(slack, 4), round(rec, 3), flush=True)
        out["languages"][lang] = {"seeds": seeds, "pass": all(x["pass"] for x in seeds)}
    passing = [x for x in T.LANGS if out["languages"][x]["pass"]]
    md += ["", "Gate, in all 3 seeds: planted H above every no-plaintext H by more than the spread. The 200 columns apply "
           "the same test after the vocabulary cut and do not gate.", "", f"Passing languages: {', '.join(passing) or 'none'}.", ""]
    (B.OUT / "gate.json").write_text(json.dumps(out, indent=1) + "\n")
    (B.OUT / "gate.md").write_text("\n".join(md + detail))


if __name__ == "__main__":
    main()
