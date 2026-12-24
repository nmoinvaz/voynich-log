"""Added after tuning returned zero recovery everywhere: does a larger lambda help, and does the planted
key score above the solved one? Development stretch and words arm only; solves no manuscript text."""
import collections, json, math
import t1777_lib as T

LAMBDA, TEMPS, MOVES = (2, 4, 8, 16, 32, 64), ((3, .3), (30, 1)), 20000000


def truth_key(model, cipher, truth):
    """The planted key, over the families the solver is given."""
    of = {w: model.index.get(t, T.KNOWN) for (w, t) in zip((w for _, l in cipher for w in l), truth)}
    return {w: of[w] for w in T.families(cipher)}


def objective(model, cipher, key, lam):
    total, _ = T.bigrams(model, cipher, key)
    count = collections.Counter(w for _, l in cipher for w in l if w in key)
    mass = collections.Counter()
    for w in T.families(cipher): mass[key[w]] += count[w]
    n = sum(mass.values())
    kl = math.fsum(m * math.log(m / (n * max(model.q[x], 1e-6))) for x, m in sorted(mass.items()) if m)
    return total - lam * kl


def main():
    T.self_test()
    solver, gl = T.Solver(), T.chain()
    data = []
    for lang in T.LANGS:
        model = T.Model(lang, "words", solver.tmp.name)
        data.append((model, *T.planted(model, 0, gl, "dev")))
    grid = [(lam, MOVES, t0, t1) for lam in LAMBDA for t0, t1 in TEMPS]
    jobs = {(p, m.lang): solver.submit(m, cipher, p, 4) for p in grid for m, cipher, _ in data}
    rows = []
    for p in grid:
        for m, cipher, truth in data:
            res = [j.result() for j in jobs[p, m.lang]]
            key = res[T.best(res)]["key"]
            tk = truth_key(m, cipher, truth)
            keyed = [key[w] for _, l in cipher for w in l if w in key]
            rows.append({"lambda": p[0], "t0": p[2], "t1": p[3], "language": m.lang,
                         "recovery": T.recovery(m, cipher, truth, key)[0], "to_other": sum(k == T.KNOWN for k in keyed) / len(keyed),
                         "obj_solved": res[T.best(res)]["obj"], "obj_planted": objective(m, cipher, tk, p[0]),
                         "S_solved": T.measure(m, cipher, key)["S"], "S_planted": T.measure(m, cipher, tk)["S"]})
            print(rows[-1], flush=True)
    (T.OUT / "sweep.json").write_text(json.dumps({"inputs": T.hashes(), "moves": MOVES, "rows": rows}, indent=1) + "\n")
    md = ["# T1777 lambda sweep on planted development text (added after tuning, not deciding)", "",
          f"Moves {MOVES:,}, 4 restarts, the best-objective one shown.", "",
          "| lambda | t0 | t1 | language | recovery | to OTHER | objective, solved | objective, planted key | S solved | S planted |",
          "|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        md.append(f"| {r['lambda']} | {r['t0']} | {r['t1']} | {r['language']} | {r['recovery']:.3f} | {r['to_other']:.0%} | "
                  f"{r['obj_solved']:,.0f} | {r['obj_planted']:,.0f} | {r['S_solved']:.4f} | {r['S_planted']:.4f} |")
    (T.OUT / "sweep.md").write_text("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
