"""T706 controls, from the q 0 records and ZL. Plan: results/t706/plan.md.
Usage: t706_controls.py REPO BIBLES WORK DL"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t695_run as D  # noqa: E402

RES = HERE.parent / "results"
SEEDS = range(980, 985)


def load(path): return json.loads((RES / path).read_text())


def adds_up(x):
    ends = [v for k, v in x["split_ends"].items() if k != "paragraph end"]
    return sum(n for n, _ in ends) == x["D"]["main"] and abs(sum(s for _, s in ends) / x["D"]["main"] - x["D"]["d"]) < 1e-12


def main():
    repo, dl = Path(sys.argv[1]).resolve(), Path(sys.argv[4])
    saved, t695 = load("t595/runs_A.json"), load("t695/scores.json")["texts"]
    a = {}
    for seed in SEEDS:
        x, old = load(f"t706/runs/q0_p0_seed{seed}.json"), load(f"t703/runs/A_p0_seed{seed}.json")
        a[seed] = dict(identical=all(x["identical"]),
                       traits=json.loads(json.dumps(x["t448"])) == saved[f"A_seed{seed}"]["t448"],
                       d_equals_t695=x["D"]["d"] == t695[f"pair|A|{seed}"]["d"], hashes=x["sha256"] == old["sha256"],
                       sound=x["sound"], split_adds_up=adds_up(x))
    x, old = load("t706/runs/q0_p100_seed980.json"), load("t703/runs/A_p100_seed980.json")
    margin = dict(hashes=x["sha256"] == old["sha256"], d=x["D"]["d"] == old["D"]["d"], split_adds_up=adds_up(x))
    zl = {}
    for key, sample in D.lines.voynich(repo, dl):
        if key.startswith("ZL3b-"):
            rows, terminal, _ = D.lines.collect(sample, False)
            zl[key[-1]] = D.score(rows, terminal)
    out = dict(a=a, margin=margin, zl=zl)
    out["pass"] = all(all(v.values()) for v in (*a.values(), margin)) \
        and (round(zl["B"]["d"], 3), round(zl["A"]["d"], 3)) == (D.WANT_B, D.WANT_A)
    (RES / "t706/controls.json").write_text(json.dumps(out, indent=1) + "\n")
    yes = lambda v: "yes" if v else "no"
    md = ["# T706 controls", "",
          "| q 0, p 0, seed | Text equals T595 | 12 trait values equal | D equals T695 | Hashes equal T703 | Reads back | Split adds up to D |",
          "|---:|---|---|---|---|---|---|"]
    md += [f"| {s} | " + " | ".join(yes(v[k]) for k in ("identical", "traits", "d_equals_t695", "hashes", "sound",
                                                        "split_adds_up")) + " |" for s, v in a.items()]
    md += ["", "| q 0, p 1, seed 980 | Hashes equal T703 | D equals T703 | Split adds up to D |", "|---|---|---|---|",
           f"| A | {yes(margin['hashes'])} | {yes(margin['d'])} | {yes(margin['split_adds_up'])} |"]
    md += ["", "| ZL | D | 95% interval | Paragraph-final D | First-word D |", "|---|---:|---|---:|---:|"]
    md += [f"| {L} | {v['d']:+.4f} | {v['low']:+.3f} to {v['high']:+.3f} | {v['final'][0]:+.3f} | {v['first'][0]:+.3f} |"
           for L, v in sorted(zl.items())]
    md += ["", f"Controls pass: {out['pass']}"]
    (RES / "t706/controls.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    if not out["pass"]: sys.exit("control-failed")


if __name__ == "__main__":
    main()
