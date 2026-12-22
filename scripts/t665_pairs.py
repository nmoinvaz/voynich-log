"""Directed pairs of line openings in ordinary prose, through T658's exact tests. See results/t665/plan.md."""
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from itertools import permutations
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
import json
import pickle
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t652_sources as src
import t658_pairs as tp
import t658_screen as ts
from t644_position import row, study, table
from t665_load import blind

ROOT = Path(__file__).resolve().parents[1] / "results/t665"
OTHER = "X"
TOP = 11


def language(key):
    return "Latin" if key in src.LATIN else {"D": "German", "H": "Middle Dutch"}.get(key[0], "French")


def classes(blocks, mutation=""):
    n = Counter("".join(blocks))
    ranked = sorted(n, key=lambda g: (-n[g], g) if mutation != "class" else (-n[g], -ord(g)))
    top = ranked[:TOP]
    for g in top:
        # T658 prints pairs through its glyph names; lowercase letters must name themselves.
        if g in "CHX" or ts.NAME.setdefault(g, g) != g:
            raise ValueError(f"letter {g} collides with a T658 code")
    return top, n


def encode(blocks, top):
    return ["".join(g if g in top else OTHER for g in s) for s in blocks]


def fixtures(mutation):
    tp.check("")
    top, _ = classes(["abbcc", "ddca", "b"], mutation)
    if top != ["b", "c", "a", "d"]:
        raise ValueError("class ranking fixture failed")
    if encode(["abz"], ["a", "b"]) != ["abX"] or blind("abzyxc") != "abxyzc" or blind("abzc") != "abzc":
        raise ValueError("coding fixture failed")


def setup(entry, mutation=""):
    top, n = classes(entry["blocks"], mutation)
    paras = [blind(s) for s in encode(entry["blocks"], top)]
    expected = ts.means(paras)
    pairs = [k for k in permutations(top + [OTHER], 2) if expected[k] >= 5]
    return top, n, paras, expected, pairs


def eligibility(pairs, expected):
    out = ["## Eligibility list", "", "| Above | Below | Expected |", "|---|---|---:|"]
    out += [f"| {ts.NAME[a]} | {ts.NAME[b]} | {float(expected[a, b]):.6f} |" for a, b in pairs]
    return "\n".join(out)


def inventory(key, entry):
    saved = (ROOT.parent / "t652/candidates.md").read_text()
    cells = next(r.split("|") for r in saved.splitlines() if r.startswith(f"| {key} |"))
    first, later = int(cells[3]), int(cells[4])
    if (entry["first"], entry["later"]) != (first, later) or sum(map(len, entry["blocks"])) != first + later:
        raise ValueError(f"line inventory differs from T652 for {key}")


def gate(key, entry, mutation, store):
    inventory(key, entry)
    top, n, paras, expected, pairs = setup(entry, mutation)
    ref = tp.profile(paras, pairs, expected)
    store.write_bytes(pickle.dumps(ref))
    print(f"# T665 · {key} power gate on shuffles\n")
    print(f"{language(key)}. {len(paras)} blocks, {sum(map(len, paras))} lines, "
          f"{sum(len(p) >= 5 for p in paras)} blocks with exchangeable middles. "
          f"{len(n)} distinct opening letters. {len(pairs)} eligible pairs.")
    table("Opening classes", "Class Openings")
    for g in top:
        row(g, n[g])
    row("other", sum(n.values()) - sum(n[g] for g in top))
    print("\n" + eligibility(pairs, expected))
    rng = Random(665)
    calls = []
    for _ in range(20):
        obs = tp.count(study.shuffled(paras, rng))
        hits, _ = tp.tests(obs, ref)
        tp.audit_hits(obs, ref, hits, "")
        calls.append(len(hits))
    table("Unplanted shuffles", "Trial Calls")
    for i, c in enumerate(calls, 1):
        row(i, c)
    with redirect_stdout(StringIO()) as log:
        recovery = tp.power(paras, ref, expected)
    print(log.getvalue().replace("## ZL single-pair controls", "## Single-pair controls"), end="")
    clean = calls.count(0)
    powered = sum(v >= 16 for v in recovery.values())
    passed = clean >= 18 and powered >= 16
    print(f"\nClean shuffles {clean}/20. Pairs at 16/20 or more: {powered}. Gate {'passed' if passed else 'failed'}.")
    return {"language": language(key), "blocks": len(paras), "lines": sum(map(len, paras)),
            "eligible": len(pairs), "clean": clean, "powered": powered, "passed": passed,
            "classes": top, "listing": eligibility(pairs, expected)}


def committed(path):
    rel = path.relative_to(ROOT.parents[1])
    git = ["git", "-C", str(ROOT.parents[1])]
    tracked = subprocess.run(git + ["ls-files", "--error-unmatch", str(rel)], capture_output=True).returncode == 0
    clean = subprocess.run(git + ["diff", "--quiet", "HEAD", "--", str(rel)]).returncode == 0
    if not (tracked and clean):
        raise SystemExit(f"{rel} must be committed before observed counts")


def observe(key, entry, hidden, mutation, store):
    plan = ROOT / "plan.md"
    committed(plan)
    passing = next(r for r in plan.read_text().splitlines() if r.startswith("Passing manuscripts:"))
    if key not in passing.split(":")[1].strip(" .").split(", "):
        raise SystemExit(f"{key} is not on the committed gate list")
    record = json.loads((ROOT / "gate" / f"{key}.json").read_text())
    if [blind(s) for s in entry["blocks"]] != hidden["blocks"] or mutation == "blind":
        raise ValueError("observed blocks differ from the gate inventory")
    inventory(key, entry)
    top, _, paras, expected, pairs = setup(entry)
    if top != record["classes"] or eligibility(pairs, expected) != record["listing"]:
        raise ValueError("classes or eligibility differ from the gate record")
    text = encode(entry["blocks"], top)
    if ts.means(text) != expected:
        raise ValueError("observed means differ")
    # The gate computed the same exact tables from the same blinded blocks.
    ref = pickle.loads(store.read_bytes()) if store.exists() else tp.profile(paras, pairs, expected)
    if list(ref) != pairs:
        raise ValueError("stored exact tables differ from the eligible pairs")
    with redirect_stdout(StringIO()) as log:
        result = tp.measure(key, text, ref, expected)
    print(f"# T665 · {key} observed pairs\n")
    print(log.getvalue().lstrip("\n"), end="")
    excess = [k for k, v in result.items() if v[0] > 0]
    short = [k for k, v in result.items() if v[0] < 0]
    kept = [k for k in short if not result[k][-1]]
    print(f"\n{len(excess)} passing excesses, {len(short)} passing deficits, "
          f"{len(short)-len(kept)} displaced.")
    return {"excess": [[tp.label(k), result[k][1], result[k][2]] for k in excess],
            "deficits": len(short), "kept": [tp.label(k) for k in kept], "eligible": len(pairs)}


def power_record(saved):
    section = saved.split("## ZL single-pair controls")[1].split("\n## ")[0]
    names = {v: k for k, v in ts.NAME.items()}
    hits = {}
    for r in section.splitlines():
        cells = [c.strip() for c in r.split("|")[1:-1]]
        if len(cells) == 7 and "→" in cells[0]:
            a, b = cells[0].split("→")
            hits[names[a], names[b]] = int(cells[5])
    return hits


def voynich(repo, dl, mutation):
    tp.check(mutation)
    tp.gc.shares.old.vx.setup(repo, dl)
    folder = repo / "voynich_20261028/data"
    path = folder / "ZL3b-n.txt"
    hidden = ts.load(path)
    expected = ts.means(hidden)
    if not (tp.ROOT / "plan.md").read_text().endswith(ts.listing(expected) + "\n"):
        raise ValueError("eligibility list changed")
    pairs = [k for k in ts.PAIRS if expected[k] >= 5]
    ref = tp.profile(hidden, pairs, expected)
    zl = ts.load(path, False)
    with TemporaryDirectory() as tmp:
        rendered = Path(tmp) / "GC-eva.txt"
        tp.gc.iv.render(dl / "ivtff/GC2a-n.txt", tp.gc.mapping.tables()["GC"], rendered)
        third = ts.load(rendered, False)
    for data, saved in ((zl, (63, 23)), (third, (62, 25))):
        if tp.ex.totals([tp.mapped(p, ("q", "C")) for p in data]) != saved:
            raise ValueError("q above ch baseline differs")
    record = (tp.ROOT / "tables.md").read_text()
    with redirect_stdout(StringIO()) as log:
        readings = [tp.measure("ZL3b", zl if mutation != "zl" else zl[1:], ref, expected)]
        for name, data in (("GC2a", third), ("IT2a", ts.load(folder / "IT2a-n.txt", False))):
            e = ts.means(data)
            readings.append(tp.measure(name, data, tp.profile(data, pairs, e), e))
        tp.report(readings, power_record(record))
    if log.getvalue() != record[record.index("\n## ZL3b\n"):]:
        raise SystemExit("T658 tables did not reproduce. No manuscript is scored.")
    rep = log.getvalue().split("Same direction before displacement filter: ")[1].split("\n")[0]
    zlx = sum(v[0] > 0 for v in readings[0].values())
    zld = [k for k, v in readings[0].items() if v[0] < 0]
    print("# T665 · T658 reproduced through the imported code\n")
    print("T658's fixtures passed. The ZL3b eligibility list matched its plan. The q above ch")
    print("baselines were 63/23 in ZL3b and 62/25 in GC2a. The ZL3b, GC2a, IT2a and replication")
    print("tables equal `results/t658/tables.md` from its ZL3b section to the end. The power")
    print("column was read from that record.")
    table("Counts", "Measure Value")
    row("ZL3b eligible pairs", len(pairs))
    row("ZL3b passing excesses", zlx)
    row("ZL3b passing deficits", len(zld))
    row("ZL3b deficits displaced", sum(readings[0][k][-1] for k in zld))
    row("Same direction in ZL3b and GC2a, before and after displacement", rep.replace(". After: ", " / ").rstrip("."))


def admitted():
    saved = (ROOT.parent / "t652/candidates.md").read_text().split("## Power and admission")[1]
    return [r.split("|")[1].strip() for r in saved.splitlines() if r.endswith("| yes |")]


def gate_list():
    print("## Gate results\n")
    print("Appended after the gates ran on shuffles and before any observed pair was counted.")
    print("Clean counts unplanted shuffles without a BH call. Powered counts pairs detected in")
    print("at least 16 of 20 single plants. Per-manuscript tables are in [gate](gate/).\n")
    table_rows = ["| ID | Language | Blocks | Lines | Eligible | Clean | Powered | Gate |",
                  "|---|---|---:|---:|---:|---:|---:|---|"]
    passing = []
    for key in admitted():
        g = json.loads((ROOT / "gate" / f"{key}.json").read_text())
        table_rows.append(f"| {key} | {g['language']} | {g['blocks']} | {g['lines']} | {g['eligible']} | "
                          f"{g['clean']}/20 | {g['powered']} | {'pass' if g['passed'] else 'set aside'} |")
        if g["passed"]:
            passing.append(key)
    print("\n".join(table_rows))
    print(f"\nPassing manuscripts: {', '.join(passing) or 'none'}.")


def summary():
    plan = (ROOT / "plan.md").read_text()
    passing = next(r for r in plan.splitlines() if r.startswith("Passing manuscripts:"))
    passing = [k for k in passing.split(":")[1].strip(" .").split(", ") if k != "none"]
    print("| ID | Language | Lines | Eligible | Powered | Excess | O/E range | Deficits | Kept deficits |")
    print("|---|---|---:|---:|---:|---:|---|---:|---:|")
    counts = []
    for key in admitted():
        g = json.loads((ROOT / "gate" / f"{key}.json").read_text())
        if key not in passing:
            print(f"| {key} | {g['language']} | {g['lines']} | {g['eligible']} | {g['powered']} | "
                  "set aside | — | — | — |")
            continue
        o = json.loads((ROOT / "observed" / f"{key}.json").read_text())
        ratios = [n/e for _, n, e in o["excess"]]
        span = f"{min(ratios):.3f}–{max(ratios):.3f}" if ratios else "—"
        counts.append(len(o["excess"]))
        print(f"| {key} | {g['language']} | {g['lines']} | {g['eligible']} | {g['powered']} | "
              f"{len(o['excess'])} | {span} | {o['deficits']} | {len(o['kept'])} |")
    if not counts:
        verdict = "Untestable"
    elif 4*sum(c >= 7 for c in counts) >= len(counts):
        verdict = "Ordinary-like"
    elif all(c < 3 for c in counts):
        verdict = "Unusual"
    else:
        verdict = "Mixed"
    print(f"\n{verdict}. {sum(c >= 7 for c in counts)}/{len(counts)} scored manuscripts have at least 7 "
          f"excess pairs, {sum(c >= 3 for c in counts)} have at least 3.")
    print("\n## Descriptive, outside the decision\n")
    print("| Text | Eligible | Raw two-sided p < .05 | Smallest p | Pair | O/E |")
    print("|---|---:|---:|---:|---|---:|")
    sources = [("ZL3b (T658)", (ROOT.parent / "t658/tables.md").read_text(), "ZL3b")]
    sources += [(key, (ROOT / "observed" / f"{key}.md").read_text(), key) for key in passing]
    rows = []
    for name, text, title in sources:
        section = text.split(f"\n## {title}\n")[1].split("\n## ")[0]
        cells = [[c.strip() for c in r.split("|")[1:-1]] for r in section.splitlines()
                 if r.startswith("| ") and r.split("|")[3].strip().isdigit()]
        best = min(cells, key=lambda c: float(c[7]))
        low = sum(float(c[7]) < .05 for c in cells)
        excess = sum(c[9] == "yes" and float(c[4]) > 1 for c in cells)
        print(f"| {name} | {len(cells)} | {low} | {float(best[7]):.3g} | {best[0]}→{best[1]} | {best[4]} |")
        rows.append({"text": name, "eligible": len(cells), "raw05": low, "excess": excess})
    (ROOT / "descriptive.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n")


def main(repo, dl, cache, mode, key, mutation):
    if mode == "list":
        gate_list()
        return
    if mode == "summary":
        summary()
        return
    fixtures(mutation)
    if mode == "voynich":
        voynich(repo, dl, mutation)
        return
    if mode == "gate":
        data = json.loads((cache / "blind.json").read_text())
        out = ROOT / "gate"
        out.mkdir(exist_ok=True)
        with redirect_stdout(StringIO()) as log:
            result = gate(key, data[key], mutation, cache / f"ref_{key}.pkl")
        (out / f"{key}.md").write_text(log.getvalue())
        (out / f"{key}.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n")
        print(f"{key}: clean {result['clean']}/20, powered {result['powered']}/{result['eligible']}, "
              f"{'pass' if result['passed'] else 'fail'}")
    elif mode == "observe":
        data = json.loads((cache / "observed.json").read_text())
        hidden = json.loads((cache / "blind.json").read_text())
        with redirect_stdout(StringIO()) as log:
            result = observe(key, data[key], hidden[key], mutation, cache / f"ref_{key}.pkl")
        out = ROOT / "observed"
        out.mkdir(exist_ok=True)
        (out / f"{key}.md").write_text(log.getvalue())
        (out / f"{key}.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n")
        print(f"{key}: {len(result['excess'])} excesses, {result['deficits']} deficits")


if __name__ == "__main__":
    args = [a for a in sys.argv[5:] if not a.startswith("--")]
    flags = [a for a in sys.argv[5:] if a.startswith("--")]
    mode = next((f[2:] for f in flags if f in ("--gate", "--observe", "--voynich", "--list", "--summary")),
                "voynich")
    main(Path(sys.argv[1]), Path(sys.argv[4]), Path(args[0]) if args else None, mode,
         args[1] if len(args) > 1 else None,
         next((f.split("=")[1] for f in flags if f.startswith("--mutate=")), ""))
