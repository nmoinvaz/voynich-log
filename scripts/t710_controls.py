"""T710 controls, from the arm a and b0 records, ZL and the plaintext. Plan: results/t710/plan.md.
Usage: t710_controls.py REPO BIBLES WORK DL"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t695_run as D  # noqa: E402
import t461_naibbe_state as N  # noqa: E402
import t710_cut as C  # noqa: E402

RES = HERE.parent / "results"
ROOT = RES / "t710"
SEEDS = range(980, 985)


def load(path): return json.loads((RES / path).read_text())


def main():
    repo, bibles, dl = Path(sys.argv[1]).resolve(), sys.argv[2], Path(sys.argv[4])
    saved = {L: load(f"t595/runs_{L}.json") for L in "AB"}
    t695 = load("t695/scores.json")["texts"]
    texts = {}
    for L in "AB":
        for seed in SEEDS:
            a, b0 = load(f"t710/runs/a_{L}_seed{seed}.json"), load(f"t710/runs/b0_{L}_seed{seed}.json")
            texts[f"{L} {seed}"] = dict(
                a=all(a["identical"]), traits=json.loads(json.dumps(a["t448"])) == saved[L][f"{L}_seed{seed}"]["t448"],
                d=a["D"]["final"] == t695[f"pair|{L}|{seed}"]["final"], b0=all(b0["identical"]),
                sound=a["sound"] and b0["sound"])
    zl = {}
    for key, sample in D.lines.voynich(repo, dl):
        if key.startswith("ZL3b-"):
            rows, terminal, _ = D.lines.collect(sample, False)
            zl[key[-1]] = D.score(rows, terminal)
    N.cipher, N.decoder = N.load_archive(repo)
    units = N.units_of("Latin")
    ends = C.unit_ends(C.verses(bibles), N.cipher.clean_line, units)
    plain = dict(units=len(units), verse_ends=len(ends), crossing=sum(ends.values()))
    got = {L: (round(zl[L]["d"], 3), round(zl[L]["final"][0], 3)) for L in "AB"}
    out = dict(texts=texts, zl=zl, plain=plain)
    out["pass"] = all(all(v.values()) for v in texts.values()) and got == {"A": (.011, .465), "B": (-.245, .265)}
    (ROOT / "controls.json").write_text(json.dumps(out, indent=1) + "\n")
    yes = lambda v: "yes" if v else "no"
    md = ["# T710 controls", "",
          "| Section, seed | Arm a equals T595 | 12 trait values equal | Paragraph-final D equals T695 | "
          "Arm b0 equals T595 | Both read back |", "|---|---|---|---|---|---|"]
    md += [f"| {k} | " + " | ".join(yes(v[c]) for c in ("a", "traits", "d", "b0", "sound")) + " |"
           for k, v in texts.items()]
    md += ["", "| ZL | D | Paragraph-final D | 95% interval | First-word D |", "|---|---:|---:|---|---:|"]
    md += [f"| {L} | {v['d']:+.4f} | {v['final'][0]:+.3f} | {v['final'][1]:+.3f} to {v['final'][2]:+.3f} | "
           f"{v['first'][0]:+.3f} |" for L, v in sorted(zl.items())]
    md += ["", f"The verses' letters, joined, are the cipher's plaintext stream of {plain['units']} units. It holds "
           f"{plain['verse_ends']} verse ends, {plain['crossing']} of them inside a unit.", "",
           f"Controls pass: {out['pass']}"]
    (ROOT / "controls.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    if not out["pass"]: sys.exit("control-failed")


if __name__ == "__main__":
    main()
