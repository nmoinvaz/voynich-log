"""Read the original and all-commas-joined panels with the same row scorers."""
import argparse
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t646_score as panel

ROOT = Path(__file__).resolve().parents[1] / "results"
ARCHIVE = ROOT / "t646"


class Jobs(panel.Run):
    def text(self, filename):
        job = "t630" if filename == "controls.json" else Path(filename).stem
        folder = self.d / job
        if not (folder / "done").is_file():
            raise ValueError(f"unfinished job {job}")
        return (folder / filename).read_text(encoding="utf-8")


def score(reader, key):
    result = getattr(panel, "r"+key)(reader)
    result["call"] = panel.call(result)
    return result


def verify(mutate):
    results = {}
    for name, subdir in (("ZL", "zl"), ("GC", "gc")):
        reader = panel.Run(ARCHIVE / subdir)
        for key in panel.ROWS + (panel.COVERED if name == "ZL" else []):
            results.setdefault(key, {})[name] = score(reader, key)
    if mutate:
        results["7b"]["GC"]["value"] = "changed"
    if panel.report(results, ARCHIVE / "plan.md").encode() != (ARCHIVE / "table.md").read_bytes():
        raise ValueError("original panel failed byte comparison")
    return results


def verdicts(archive, estimates):
    print("\n## T646 row rule")
    print("\n| Reading | Testable | Replicates | Weaker | Contradicts | Not testable | Share | Verdict |")
    print("|---|---:|---:|---:|---:|---:|---:|---|")
    for name, scores in (("Original", {k: archive[k]["GC"] for k in panel.ROWS}), ("Joined", estimates)):
        c, n, share, verdict = panel.verdict([r["call"] for r in scores.values()])
        print(f"| {name} | {n} | {c['replicates']} | {c['weaker']} | {c['contradicts']} | "
              f"{c['not testable']} | {share:.2%} | {verdict} |")


def control_detail(joined, mutation):
    print("\n## T327 controls")
    print("\n| Reading | A rhyme z | A margin z | B rhyme z | B margin z | Odd cells | Allowed | Pass |")
    print("|---|---:|---:|---:|---:|---:|---:|---|")
    for name, reader in (("Original", panel.Run(ARCHIVE / "gc")), ("Joined", joined)):
        pos, negatives = {}, []
        for d in reader.json("t327c.out"):
            t, lang, pairing, f, g = (d[k] for k in ("text", "lang", "pairing", "fx", "fy"))
            if t == "planted":
                if f == g == "L":
                    pos[lang, pairing] = d["same_z"]
                continue
            if "nw" in (f, g) or t == "linestyle" and not pairing.startswith("word i"):
                continue
            for x, y, obs, exp, z in d["cells"]:
                negatives.append((t, lang, pairing, f, g, x, y, obs, exp, z))
        zs = [pos[sec, relation] for sec in "AB" for relation in ("word i -> word i+1", "line end -> next line end")]
        passed = all(a >= 4 and b <= -4 for a, b in zip(zs[::2], zs[1::2])) and len(negatives) <= 3
        if mutation == 'control':
            passed = not passed
        if passed != panel.c327(reader):
            raise ValueError("T327 control reconstruction differs")
        cells = " | ".join(f"{v:+.2f}" for v in zs)
        print(f"| {name} | {cells} | {len(negatives)} | 3 | {passed} |")
    print("\nJoined negative-control cells. F and L mean first and last glyph of a word.")
    print("\n| Sample | Section | Pair | Features | Glyphs | Observed | Expected | z |")
    print("|---|---|---|---|---|---:|---:|---:|")
    for t, sec, relation, f, g, x, y, obs, exp, z in negatives:
        print(f"| {t} | {sec} | {relation} | {f} {g} | {x} → {y} | {obs} | {exp:.3f} | {z:+.2f} |")


def report(archive, mutation):
    joined = Jobs(ROOT / "t734/all")
    estimates = {k: score(joined, k) for k in panel.ROWS}
    print("# Word boundaries in the GC panel")
    print("\nThe original T646 bars and controls apply. Row 7b uses the original single-seed script here.")
    print("\n| Row | Claim | Original | Call | Joined | Call |\n|---|---|---|---|---|---|")
    scored = estimates.copy()
    for line in (ARCHIVE / "table.md").read_text().splitlines():
        fields = [v.strip() for v in line.split("|")[1:-1]]
        if not fields or fields[0] not in estimates:
            continue
        key, claim = fields[:2]
        old, new = archive[key]["GC"], estimates.pop(key)
        if key == "10c":
            old, new = [dict(r, value=r["value"].replace(" in ", " vs ")) for r in (old, new)]
        print(f"| {key} | {claim} | {old['value']} | {old['call']} | {new['value']} | {new['call']} |")
    if estimates:
        raise ValueError("unreported rows")
    verdicts(archive, scored)
    control_detail(joined, mutation)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("control", "all"))
    parser.add_argument("--mutate", choices=("archive", "control"))
    args = parser.parse_args()
    results = verify(args.mutate == "archive")
    if args.mode == "control":
        counts = Counter(results[key]["GC"]["call"] for key in panel.ROWS)
        print("T646 table reproduced byte for byte.\n\n| Original GC call | Rows |\n|---|---:|")
        for name, count in sorted(counts.items()):
            print(f"| {name} | {count} |")
    else:
        report(results, args.mutate)
