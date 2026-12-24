"""T1789 gate: T1774's check values, the German plant and raw German. Computes no model value.
Usage: python3.14 -B -s scripts/t1789_gate.py WORKDIR"""
import json, re, statistics, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1789_lib as T  # noqa: E402

L = T.L
KEYS = ("edge", "types", "scorecard_misses", "r", "section_words", "words", "sha256")


def reproduction(work):
    saved = json.loads((T.ROOT / "results/t1774/gen.json").read_text())["runs"]
    want = {(r["model"], r["section"]): r for r in saved if r["hashseed"] == 0}
    rows = []
    for run in T.pool([(work, m, s, seed, 0) for m, seed in T.MODELS.items() for s in "AB"]):
        ref = want[run["model"], run["section"]]
        differ = [k for k in KEYS if run.get(k) != ref.get(k)]
        if ref["same_as_saved"] and not run.get("same_as_saved"): differ.append("same_as_saved")
        rows.append(dict(run, differ=differ, ok=not run["exit"] and not differ))
    return rows


def forecast():
    p = subprocess.run([sys.executable, "-B", "-s", str(T.HERE / "t1776_explore_plant_band.py"), str(T.ROOT), "German"],
                       capture_output=True, text=True, check=True)
    got = p.stdout.strip().splitlines()
    doc = (T.ROOT / "results/t1776/explore.md").read_text()
    section = doc.split("## Planted spellings against the merge bands (power forecast for T1789)\n", 1)[1]
    want = re.search(r"^German \d+ tokens\n(?:\|.*\n)+(?=\n)", section, flags=re.M)[0].splitlines()
    return got, got == want


def german_raw():
    words = [tuple(w) for s in L.sentences("German") for w in s]
    out = []
    for i in range(5):
        seg = words[i * T.NTOK:(i + 1) * T.NTOK]
        assert len(seg) == T.NTOK
        out.append(T.score([seg[j:j + T.WIDTH] for j in range(0, T.NTOK, T.WIDTH)]))
    return out


def main():
    T.self_test()
    T.check_copy()
    work = Path(sys.argv[1]).resolve(); work.mkdir(parents=True, exist_ok=True)
    repro = reproduction(work)
    got, same = forecast()
    three = [re.findall(r"[\d.]+", x) for x in got if re.match(r"\| \d \| 3 \|", x)]
    assert len(three) == 5
    plant = dict(G=statistics.median(float(x[2]) for x in three), removed=statistics.median(float(x[3]) for x in three) / 100)
    raw_runs = german_raw()
    raw = T.median_of(raw_runs)
    tests = {"reproduction": all(r["ok"] for r in repro), "forecast": same, "plant in band A": T.matches(plant, "A"),
             "raw German matches neither": not T.matches(raw, "A") and not T.matches(raw, "B")}
    passed = all(tests.values())
    md = ["# T1789 gate", "", "| model | section | seed | words | sha256 | differs from T1774 |", "|---|---|---:|---:|---|---|"]
    md += [f"| {r['model']} | {r['section']} | {r['seed']} | {r.get('words', 0):,} | {r.get('sha256', '')[:16]} | {', '.join(r['differ']) or 'nothing'} |" for r in repro]
    md += ["", "## German plant, as printed", "", *got, "", "## Raw German, five runs", "",
           "| run | tokens | link | G | removed |", "|---:|---:|---:|---:|---:|"]
    md += [f"| {i} | {r['tokens']:,} | {r['link']:.4f} | {r['G']:.3f} | {r['removed']:.1%} |" for i, r in enumerate(raw_runs)]
    md += ["", "| test | value | verdict |", "|---|---|---|",
           f"| reproduction | {sum(r['ok'] for r in repro)} of {len(repro)} texts and check values equal | {'pass' if tests['reproduction'] else 'FAIL'} |",
           f"| forecast table | {'equal' if same else 'differs'} | {'pass' if same else 'FAIL'} |",
           f"| plant, 3 spellings, median | G {plant['G']:.3f}, removed {plant['removed']:.1%}; A matched {T.matches(plant, 'A')}, B matched {T.matches(plant, 'B')} | {'pass' if tests['plant in band A'] else 'FAIL'} |",
           f"| raw German, median | G {raw['G']:.3f}, removed {raw['removed']:.1%}; A matched {T.matches(raw, 'A')}, B matched {T.matches(raw, 'B')} | {'pass' if tests['raw German matches neither'] else 'FAIL'} |",
           "", f"Gate: {'passed' if passed else 'FAILED'}."]
    T.write("gate", dict(reproduction=repro, forecast=got, plant=plant, raw=raw_runs, raw_median=raw, tests=tests, passed=passed), md)
    print("\n".join(md))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
