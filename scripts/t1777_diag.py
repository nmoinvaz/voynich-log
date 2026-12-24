"""OTHER's share under the planted true key against the solver's frequency target q. No solve; added after the gate."""
import collections, json, math
import t1777_lib as T


def main():
    solver, gl = T.Solver(), T.chain()
    out = {"inputs": T.hashes(), "rows": []}
    md = ["# T1777 why the gate failed: OTHER under the planted true key (no solve, not deciding)", "",
          "Seed 1 of the gate stretch. Keyed tokens are those in the 300 commonest families.", "",
          "| arm | language | q of OTHER (frequency target) | OTHER among all tokens | OTHER among keyed tokens | "
          "keyed tokens | KL of true key from q (nats) |", "|---|---|---:|---:|---:|---:|---:|"]
    for arm in T.ARMS:
        for lang in T.LANGS:
            model = T.Model(lang, arm, solver.tmp.name)
            cipher, truth = T.planted(model, 1, gl)
            toks = [w for _, l in cipher for w in l]
            fams = set(T.families(cipher))
            unit = [model.index.get(t, T.KNOWN) for t in truth]
            keyed = [u for w, u in zip(toks, unit) if w in fams]
            mass = collections.Counter(keyed)
            kl = math.fsum(m / len(keyed) * math.log(m / (len(keyed) * max(model.q[u], 1e-6))) for u, m in sorted(mass.items()))
            row = {"arm": arm, "language": lang, "q_other": model.q[T.KNOWN], "other_all": unit.count(T.KNOWN) / len(unit),
                   "other_keyed": mass[T.KNOWN] / len(keyed), "keyed": len(keyed), "kl": kl}
            out["rows"].append(row)
            md.append(f"| {arm} | {lang} | {row['q_other']:.1%} | {row['other_all']:.1%} | {row['other_keyed']:.1%} | "
                      f"{row['keyed']:,} | {row['kl']:.3f} |")
    (T.OUT / "diag.json").write_text(json.dumps(out, indent=1) + "\n")
    (T.OUT / "diag.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
