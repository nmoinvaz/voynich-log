"""After the gate: the highest recovery any key could reach on the planted texts. Solves nothing."""
import json, tempfile
import t1784_lib as L
from t1784_lib import T


def main():
    gate = json.loads((L.OUT / "gate.json").read_text())
    gl = T.chain()
    md = ["# T1784: recovery ceiling on the planted texts (added after the gate, not deciding)", "",
          "| language | seed | recovery | ceiling | share of ceiling reached |", "|---|---:|---:|---:|---:|"]
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        for lang in T.LANGS:
            model = L.Model(lang, tmp)
            for row in gate["languages"][lang]["seeds"]:
                cipher, truth = L.planted(model, row["seed"], gl)
                keyed = set(T.families(cipher))
                true = {w: model.index[t] for w, t in zip((w for _, l in cipher for w in l), truth)
                        if w in keyed and t in model.index}
                top = T.recovery(model, cipher, truth, true)[0]
                rows.append({"language": lang, "seed": row["seed"], "recovery": row["recovery"], "ceiling": top})
                md.append(f"| {lang} | {row['seed']} | {row['recovery']:.3f} | {top:.3f} | {row['recovery'] / top:.0%} |")
    (L.OUT / "diag.json").write_text(json.dumps({"inputs": T.hashes(), "rows": rows}, indent=1) + "\n")
    (L.OUT / "diag.md").write_text("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
