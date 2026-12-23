"""T1601: T1607's glyph drift test on generated and gibberish texts. Method: results/t1601/plan.md.

Usage: t1601_run.py check | texts|pairs|control|score DL RESEARCH  [--out DIR]
DL is the download folder, RESEARCH the voynich-research checkout.
"""
import hashlib
import json
import random
import re
import struct
import sys
import types
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


class float32(float):
    """The one numpy type t458_selfcite uses, so that it runs on the standard library."""
    def __new__(cls, x):
        return float.__new__(cls, struct.unpack("<f", struct.pack("<f", x))[0])

    def __truediv__(self, other):
        return float32(float(self) / float(other))


sys.modules["numpy"] = types.SimpleNamespace(float32=float32)

import t458_selfcite as timm_port  # noqa: E402
import t1607  # noqa: E402

t1600 = t1607.t1600
PAIRS, LABEL = t1600.GLYPH_PAIRS, t1600.LABEL
CI_SEED, RESAMPLES, DRAWS = 1601, 1000, 20
NAIBBE = "voynich_20261028/controls/generated/naibbe_ciphertext.txt"
GIBBERISH = "gaskell/repo/data/gibberish_transcriptions.zip"
GLYPHS = "timm_gen/repo/source/src/main/java/de/voynich/text/Glyph.java"
SOURCES = {
    "Naibbe": ("research", NAIBBE, "0a513353388ab77af3650c2e9906bc8d5d9563f90bee3fa34ebc7f4089891f60"),
    "Timm glyph tables": ("dl", GLYPHS, "130222af0e736a79dbfa507b24d0a2d182169ece6899ea64ac9147fc11c5169e"),
    "Gaskell": ("dl", GIBBERISH, "a4bfa58af956603ab6607227ad640e01cb695c7b492c6914488bd30f6d0aebbe"),
}
TIMM_SEEDS, TIMM_LINES = (19, 1, 2, 3), 1200
DECIDING = ("Naibbe", "Timm", "Gaskell")
BESIDE = ("Timm uncut", "Timm poured")
REQUIRED = ("Naibbe", "Timm")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def as_lines(word_lists):
    """t1600.load's shape, with its rule that a line needs 4 words."""
    return [("?", "?", list(w)) for w in word_lists if len(w) >= 4]


def pour(words, template):
    """Fill lines of the template's lengths with the word stream, stopping at the last full line."""
    out, at = [], 0
    for n in template:
        if at + n > len(words):
            break
        out.append(words[at:at + n])
        at += n
    return out


def cut(lines, template):
    return [line[:n] for line, n in zip(lines, template)]


def gibberish_words(line):
    return [w for w in (re.sub(r"[\W\d_]+", "", t) for t in line.lower().split()) if w]


def timm_lines(dl):
    logged = json.loads((ROOT / "results" / "t686" / "check.json").read_text())["sha256"]["runs"]
    out = []
    for seed in TIMM_SEEDS:
        run = timm_port.generate(dl, seed, TIMM_LINES)
        if sha(("\n".join(run) + "\n").encode()) != logged[str(seed)]:
            raise ValueError(f"Timm seed {seed} differs from T686's run")
        out += [line.split() for line in run]
    return out


def template_of(gc):
    return [len(words) for _, _, words in gc]


def build(dl, research):
    """name -> lines, for GC2a's template and every measured text."""
    roots = {"dl": Path(dl), "research": Path(research)}
    for name, (root, path, want) in SOURCES.items():
        if sha((roots[root] / path).read_bytes()) != want:
            raise ValueError(f"{name}: source differs from the plan")
    template = template_of(t1600.read(dl, "GC2a"))
    naibbe = [w for line in (Path(research) / NAIBBE).read_text(encoding="utf-8").splitlines() for w in line.split()]
    timm = timm_lines(dl)
    full = [line for line in timm if len(line) >= 4]
    if len(full) < len(template):
        raise ValueError("Timm text is shorter than GC2a")
    gibberish = []
    with zipfile.ZipFile(Path(dl) / GIBBERISH) as z:
        for member in sorted(z.namelist()):
            if Path(member).name.startswith("Gibberish - ") and member.endswith(".txt"):
                gibberish += [gibberish_words(l) for l in z.read(member).decode("utf-8").splitlines()]
    return {
        "Naibbe": as_lines(pour(naibbe, template)),
        "Timm": as_lines(cut(full, template)),
        "Gaskell": as_lines(gibberish),
        "Timm uncut": as_lines(full[:len(template)]),
        "Timm poured": as_lines(pour([w for line in timm for w in line], template)),
    }


def shape(lines):
    words = [w for _, _, line in lines for w in line]
    return {"lines": len(lines), "words": len(words), "mid_tokens": sum(len(l) - 2 for _, _, l in lines),
            "types": len(set(words)),
            "sha256": sha("".join(" ".join(l) + "\n" for _, _, l in lines).encode())}


def interval(lines, lists):
    """(D, low, high) per glyph pair from resampled lines; the pair list stays fixed."""
    rnd = random.Random(CI_SEED)
    values = {g: [] for g in lists}
    for _ in range(RESAMPLES):
        sums = t1600.totals(rnd.choices(lines, k=len(lines)))
        for g, pairs in lists.items():
            values[g].append(t1600.statistic(pairs, sums)[0])
    point = t1600.totals(lines)
    out = {}
    for g, v in values.items():
        v.sort()
        out[g] = {"D": t1600.statistic(lists[g], point)[0], "low": v[24], "high": v[974]}
    return out


def reproduces(judged, ci):
    return judged["pass"] and judged["D"] > 0 and ci["low"] <= judged["D"] <= ci["high"]


def outcome(judged, ci, target):
    if judged is None:
        return "untestable"
    if reproduces(judged, ci):
        return "reproduces"
    return "no power" if target < t1607.POWER * judged["q99"] else "does not"


def measure(lines):
    """Judged row per glyph pair on the text's own twin list, None with fewer than 5 twin pairs."""
    lists = t1600.twins(t1600.mid_counts(lines))
    tested = {g: lists[g] for g in PAIRS if len(lists[g]) >= t1600.MIN_PAIRS}
    null = t1600.nulls(lines, tested, {"all": (None, None)}) if tested else {}
    sums = t1600.totals(lines)
    return lists, {g: t1600.judge(tested[g], sums, null["all", g]) if g in tested else None for g in PAIRS}


def verdict(outcomes, gates):
    """outcomes: text -> glyph -> outcome, for gated glyphs only."""
    if any(o == "reproduces" for row in outcomes.values() for o in row.values()):
        return "refuted"
    if not all(gates.values()):
        return "control-failed"
    if all(outcomes[t][g] == "does not" for t in REQUIRED for g in PAIRS):
        return "supported"
    return "undecided"


def closest(results, ci, gated):
    def key(name):
        rows = [(g, results[name][g]) for g in gated if results[name][g]["D"] is not None]
        if not rows:
            return (0, 0, float("inf"), name)
        return (-sum(r["outcome"] == "reproduces" for _, r in rows), -sum(r["pass"] for _, r in rows),
                sum(abs(r["D"] - ci[g]["D"]) for g, r in rows) / len(rows), name)
    return min(DECIDING, key=key)


def run_texts(dl, research, out):
    texts = build(dl, research)
    data = {"sources": {n: {"path": p, "sha256": s} for n, (_, p, s) in SOURCES.items()},
            "template": shape(t1600.read(dl, "GC2a")), "texts": {n: shape(l) for n, l in texts.items()}}
    t1600.dump(out, "texts.json", data)
    md = ["# T1601 texts", "", "Counts only; no position is read. Lines hold 4 words or more.", "",
          "| Text | Lines | Words | Mid-line words | Types | SHA-256 of the lines |", "|---|---:|---:|---:|---:|---|"]
    for name, row in [("GC2a", data["template"]), *data["texts"].items()]:
        md.append(f"| {name} | {row['lines']:,} | {row['words']:,} | {row['mid_tokens']:,} | {row['types']:,} | "
                  f"`{row['sha256']}` |")
    (out / "texts.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def run_pairs(dl, research, out):
    md = ["# T1601 twin pairs", "", "Mid-line token counts only; no position is read.", "",
          "| Text | ch / sh | o / qo | t / k |", "|---|---:|---:|---:|"]
    data = {}
    for name, lines in build(dl, research).items():
        counts = t1600.mid_counts(lines)
        lists = t1600.twins(counts)
        data[name] = {g: [[a, b, counts[a], counts[b]] for a, b in v] for g, v in lists.items()}
        md.append(f"| {name} | " + " | ".join(str(len(lists[g])) for g in PAIRS) + " |")
    t1600.dump(out, "pairs.json", data)
    (out / "pairs.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def voynich(dl):
    stored = t1600.stored_pairs(ROOT / "results" / "t1607", "GC2a")
    ci = interval(t1600.read(dl, "GC2a"), stored)
    scored = json.loads((ROOT / "results" / "t1607" / "score.json").read_text())["GC2a"]["all"]
    for g in PAIRS:
        if abs(ci[g]["D"] - scored[g]["D"]) > 1e-12:
            raise ValueError(f"{g}: GC2a D differs from T1607's")
    return ci


def run_control(dl, research, out):
    ci = voynich(dl)
    lines = build(dl, research)["Timm"]
    lists = t1600.twins(t1600.mid_counts(lines))
    tested = {g: lists[g] for g in PAIRS if len(lists[g]) >= t1600.MIN_PAIRS}
    null = t1600.nulls(lines, tested, {"all": (None, None)}) if tested else {}
    data = {"interval": ci, "pairs": {}}
    for g in PAIRS:
        target = t1607.LOGGED[g]["zl_D"]
        row = data["pairs"][g] = {"target": target, "twin_pairs": len(lists[g]), "gate": False}
        if g not in tested:
            continue
        row["q99"] = t1600.percentile99(null["all", g])
        row["p"], row["calibrated_D"], row["short_of_target"] = t1600.calibrate(lines, lists[g], g, target)
        for arm, p in (("planted", row["p"]), ("unplanted", 0.0)):
            sums = [t1600.totals(t1600.copy_of(lines, g, f"{t1600.SEED}:{arm}:{g}:{k}", p)) for k in range(DRAWS)]
            runs = [t1600.judge(lists[g], s, null["all", g]) for s in sums]
            row[arm] = {"passes": sum(r["pass"] for r in runs), "reproduces": sum(reproduces(r, ci[g]) for r in runs),
                        "inside": sum(ci[g]["low"] <= r["D"] <= ci[g]["high"] for r in runs),
                        "mean_D": sum(r["D"] for r in runs) / DRAWS, "draws": runs}
        row["gate"] = row["planted"]["reproduces"] >= 18 and row["unplanted"]["passes"] <= 1
    t1600.dump(out, "control.json", data)
    md = ["# T1601 control", "", "GC2a's D and its 95% interval from 1,000 resamples of lines (seed 1601).", "",
          "| Pair | GC2a D | Low | High |", "|---|---:|---:|---:|"]
    md += [f"| {LABEL[g]} | {r['D']:+.4f} | {r['low']:+.4f} | {r['high']:+.4f} |" for g, r in ci.items()]
    md += ["", "Copies of the cut Timm text shuffled within each line. Counts are of 20 copies.", "",
           "| Pair | Twin pairs | Target | p | Null q99 | Arm | Mean D | Pass T1600's bar | Inside interval | "
           "Reproduce | Gate |", "|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---|"]
    for g, row in data["pairs"].items():
        gate = "passes" if row["gate"] else "**control-failed**"
        if "p" not in row:
            md.append(f"| {LABEL[g]} | {row['twin_pairs']} | {row['target']:+.4f} | - | - | - | - | - | - | - | {gate} |")
            continue
        for arm in ("planted", "unplanted"):
            a = row[arm]
            md.append(f"| {LABEL[g]} | {row['twin_pairs']} | {row['target']:+.4f} | {row['p']:.4f} | {row['q99']:+.4f} | "
                      f"{arm} | {a['mean_D']:+.4f} | {a['passes']} | {a['inside']} | {a['reproduces']} | {gate} |")
    (out / "control.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def run_score(dl, research, out):
    control = json.loads((out / "control.json").read_text())
    ci = control["interval"]
    gates = {g: control["pairs"][g]["gate"] for g in PAIRS}
    gated = [g for g in PAIRS if gates[g]]
    if not gated:
        raise ValueError("no pair passed the control, so nothing is scored")
    results = {}
    for name, lines in build(dl, research).items():
        lists, rows = measure(lines)
        results[name] = {}
        for g in gated:
            judged = rows[g]
            row = dict(judged) if judged else {"D": None, "pass": False, "pairs": len(lists[g])}
            row["outcome"] = outcome(judged, ci[g], control["pairs"][g]["target"])
            results[name][g] = row
    decided = {t: {g: r["outcome"] for g, r in results[t].items()} for t in DECIDING}
    data = {"texts": results, "verdict": verdict(decided, gates), "closest": closest(results, ci, gated)}
    t1600.dump(out, "score.json", data)
    md = ["# T1601 score", "", f"Verdict: **{data['verdict']}**. Closest text: {data['closest']}.", "",
          "D is A minus B within twin pairs, as in T1600. A text reproduces a pair if it passes T1600's three-part",
          "bar and D lies inside GC2a's interval.", ""]
    for title, names in (("Deciding", DECIDING), ("Other cuts of the Timm text (not deciding)", BESIDE)):
        md += [f"## {title}", "", "| Text | Pair | D | Text null q99 | Strata | Twins ahead | GC2a D | GC2a interval | "
               "Outcome |", "|---|---|---:|---:|---:|---:|---:|---|---|"]
        for name in names:
            for g, r in results[name].items():
                band = f"{ci[g]['low']:+.4f} to {ci[g]['high']:+.4f}"
                if r["D"] is None:
                    cells = f"- | - | - | {r['pairs']} listed"
                else:
                    cells = f"{r['D']:+.4f} | {r['q99']:+.4f} | {t1600.fmt(r['strata'])} | {r['ahead']}/{r['pairs']}"
                md.append(f"| {name} | {LABEL[g]} | {cells} | {ci[g]['D']:+.4f} | {band} | {r['outcome']} |")
        md.append("")
    md.append("Junction model 3: not available (see plan.md).")
    (out / "score.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def check():
    t1607.check()
    assert float32(1) / float32(5) == float32(.2) and not float32(1) / float32(5) < float32(.2)
    assert pour(list("abcdefg"), [3, 3, 3]) == [list("abc"), list("def")]
    assert cut([["a", "b", "c"], ["d"]], [2, 2]) == [["a", "b"], ["d"]]
    assert as_lines([["a"] * 3, ["a"] * 4]) == [("?", "?", ["a"] * 4)]
    assert gibberish_words("Zír, do'nt __________ 2 ok.\r") == ["zír", "dont", "ok"]
    lines = [("?", "?", ["x", "chy", "shy", "x"])] * 3
    assert interval(lines, {"ch": [("chy", "shy")]})["ch"]["low"] < 0
    ci = {"low": 0.02, "high": 0.06}
    assert outcome(None, ci, 0.05) == "untestable"
    assert outcome({"pass": True, "D": 0.05, "q99": 0.04}, ci, 0.05) == "reproduces"
    assert outcome({"pass": True, "D": 0.07, "q99": 0.02}, ci, 0.05) == "does not"
    assert outcome({"pass": False, "D": 0.01, "q99": 0.04}, ci, 0.05) == "no power"
    miss = {t: dict.fromkeys(PAIRS, "does not") for t in DECIDING}
    gates = dict.fromkeys(PAIRS, True)
    assert verdict(miss, gates) == "supported"
    assert verdict({**miss, "Gaskell": dict.fromkeys(PAIRS, "untestable")}, gates) == "supported"
    assert verdict({**miss, "Naibbe": {**miss["Naibbe"], "o": "no power"}}, gates) == "undecided"
    assert verdict({**miss, "Gaskell": {**miss["Gaskell"], "t": "reproduces"}}, gates) == "refuted"
    assert verdict(miss, {**gates, "o": False}) == "control-failed"
    print("check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1601"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, dl, research = args
    out.mkdir(parents=True, exist_ok=True)
    {"texts": run_texts, "pairs": run_pairs, "control": run_control, "score": run_score}[phase](dl, research, out)


if __name__ == "__main__":
    main()
