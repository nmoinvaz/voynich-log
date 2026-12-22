"""T699 controls on the p0 records and on ZL B. Plan: results/t699/plan.md.
Usage: t699_controls.py REPO BIBLES WORK DL"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t695_run as D  # noqa: E402

RES = HERE.parent / "results"
SEEDS = range(980, 985)


def main():
    repo, dl = Path(sys.argv[1]).resolve(), Path(sys.argv[4])
    saved = json.loads((RES / "t595/runs_B.json").read_text())
    t695 = json.loads((RES / "t695/scores.json").read_text())["texts"]
    rows = {}
    for seed in SEEDS:
        x = json.loads((RES / f"t699/runs/p0_seed{seed}.json").read_text())
        rows[seed] = dict(identical=all(x["identical"]),
                          traits=json.loads(json.dumps(x["t448"])) == saved[f"B_seed{seed}"]["t448"],
                          d=x["D"]["d"], d_equals_t695=x["D"]["d"] == t695[f"pair|B|{seed}"]["d"], sound=x["sound"])
    zl = None
    for key, sample in D.lines.voynich(repo, dl):
        if key == "ZL3b-B":
            r, terminal, _ = D.lines.collect(sample, False)
            zl = D.score(r, terminal)
    out = dict(seeds=rows, zl_b=zl)
    out["pass"] = all(v["identical"] and v["traits"] and v["d_equals_t695"] and v["sound"] for v in rows.values()) \
        and round(zl["d"], 3) == D.WANT_B
    (RES / "t699/controls.json").write_text(json.dumps(out, indent=1) + "\n")
    yes = lambda b: "yes" if b else "no"
    md = ["# T699 controls", "", "| Seed | p0 text equals T595 | 12 trait values equal T595 | p0 D | D equals T695 | Reads back |",
          "|---:|---|---|---:|---|---|"]
    md += [f"| {s} | {yes(v['identical'])} | {yes(v['traits'])} | {v['d']:+.4f} | {yes(v['d_equals_t695'])} | {yes(v['sound'])} |"
           for s, v in rows.items()]
    md += ["", f"ZL B through T667's code: D {zl['d']:+.4f} ({zl['low']:+.3f} to {zl['high']:+.3f}), paragraph-final "
           f"{zl['final'][0]:+.3f}, first word {zl['first'][0]:+.3f}.", "", f"Controls pass: {out['pass']}"]
    (RES / "t699/controls.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    if not out["pass"]: sys.exit("control-failed")


if __name__ == "__main__":
    main()
