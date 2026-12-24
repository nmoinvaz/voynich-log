"""T1774 gate: the positive control, the negative control and the ZL3b reproduction.
Usage: python3.14 -B -s scripts/t1774_gate.py"""
import json, re, statistics as st, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1768_lib as L  # noqa: E402
import t1774_stat as T  # noqa: E402

OUT = HERE.parent / "results/t1774"
ZL = {"A": .040, "B": .078}


def check_copy():
    def body(text, name): return re.search(rf"^def {name}\(.*?(?=\n\ndef )", text, flags=re.S | re.M)[0]
    old = subprocess.run(["git", "show", "dc1e8060:scripts/t1774_explore.py"], cwd=HERE, capture_output=True, text=True, check=True).stdout
    new = (HERE / "t1774_stat.py").read_text()
    for name in ("mi", "entropy", "u", "nine"):
        a, b = (re.search(rf"^def {name}\(.*?(?=\n\n(?:def|#)|\Z)", s, flags=re.S | re.M)[0].rstrip() for s in (old, new))
        assert a == b, name


def main():
    check_copy()
    words = [tuple(w) for s in L.sentences("Latin") for w in s]
    stream = "".join("".join(w) for w in words)
    v = L.voynich()
    texts = {"Latin, e as space": T.nine([tuple(x) for x in stream.split("e") if x]), "Latin": T.nine(words),
             "ZL A": [[tuple(w) for w in ln] for ln in v["ZL A"]], "ZL B": [[tuple(w) for w in ln] for ln in v["ZL B"]]}
    res = {n: {str(s): T.measure(lines, s) for s in T.STAT_SEEDS} for n, lines in texts.items()}
    tests = {"positive": all(r["S"] >= .25 for r in res["Latin, e as space"].values()),
             "negative": all(r["S"] <= .17 for r in res["Latin"].values())}
    for lg, want in ZL.items():
        tests[f"ZL {lg}"] = all(abs(r["u_space"] - want) <= .01 for r in res[f"ZL {lg}"].values())
    ref = {lg: st.median(r["u_space"] for r in res[f"ZL {lg}"].values()) for lg in "AB"}
    passed = all(tests.values())
    (OUT / "gate.json").write_text(json.dumps(dict(runs=res, tests=tests, ref=ref, passed=passed), indent=1) + "\n")
    md = ["# T1774 gate", "", "| text | seed | U_space | S | below / eligible | median glyph U | cv | words |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for n, r in res.items():
        for s, x in r.items():
            md.append(f"| {n} | {s} | {x['u_space']:.4f} | {x['S']:.3f} | {x['below']} of {x['eligible']} | "
                      f"{x['median_glyph_u']:.3f} | {x['cv']:.3f} | {x['words']:,} |")
    md += ["", "| test | bar | verdict |", "|---|---|---|",
           f"| positive: Latin, e as space | S >= .25 at 5 of 5 seeds | {'pass' if tests['positive'] else 'FAIL'} |",
           f"| negative: Latin | S <= .17 at 5 of 5 seeds | {'pass' if tests['negative'] else 'FAIL'} |",
           f"| ZL3b A | U_space within .01 of .040 | {'pass' if tests['ZL A'] else 'FAIL'} |",
           f"| ZL3b B | U_space within .01 of .078 | {'pass' if tests['ZL B'] else 'FAIL'} |",
           "", f"Gate: {'passed' if passed else 'FAILED'}. Reference U_space (median): A {ref['A']:.4f}, B {ref['B']:.4f}."]
    (OUT / "gate.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
