"""T1523: compare T397's printed values with the recount; write checks.csv and unstated.csv."""
import csv
import re
import statistics
import sys
from pathlib import Path

import t1523_load as L

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "results/t1523"


def read(name):
    got = {}
    for line in (OUT / name).read_text().splitlines():
        text, quantity, value, se, tol = line.split("\t")
        got[text, quantity] = (value, float(se) if se else None, float(tol) if tol else None)
    return got


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def targets():
    """[(text, quantity, printed, source)] from t397.md and t395.md."""
    out = []
    for n, line in enumerate((ROOT / "results/t397/t397.md").read_text().splitlines(), 1):
        src = f"results/t397/t397.md:{n}"
        row = cells(line) if line.startswith("|") else []
        if row and (row[0].startswith("Voynich ") or row[0].startswith("Timm")):
            text = "Timm" if row[0].startswith("Timm") else row[0].removeprefix("Voynich ")
            out += [(text, q, v, src) for q, v in zip((*L.SLOTS, "label", "first2", "last2"), row[1:])]
        elif row and row[0].startswith("control: "):
            text = row[0].removeprefix("control: ").removesuffix(" cores shuffled / planted")
            negative, planted = row[3].split(" / ")
            called = re.fullmatch(r"(.*) \((pass|FAIL)\)", row[6])
            out += [(text, "cores_shuffled", negative, src), (text, "cores_planted", planted, src),
                    (text, "planted_label", called[1], src), (text, "controls", called[2], src)]
        elif row and row[0] in ("Latin", "Italian", "German"):
            out += [(row[0], "first2", row[1], src), (row[0], "last2", row[2], src)]
        elif line.startswith("Controls:"):
            out.append(("all cells", "verdict", line.rstrip(".").split("Verdict: ")[1], src))
    md = (ROOT / "results/t395/t395.md").read_text().splitlines()
    for n, line in enumerate(md, 1):
        src = f"results/t395/t395.md:{n}"
        if line.startswith("Slots ("):
            for name, pct in re.findall(r"(ZL A|ZL B|IT A|IT B|Timm) ([\d.]+)%", line):
                out.append((name, "coverage", pct, src))
        row = cells(line) if line.startswith("|") else []
        if len(row) > 3 and (row[0].startswith("Voynich ") or row[0] == "Timm generator"):
            text = "Timm" if row[0].startswith("Timm") else row[0].removeprefix("Voynich ")
            out.append((text, "conforming", row[2].replace(",", ""), src))
    return out


def judge(value, printed, tol):
    """(pass, tolerance shown)."""
    if re.fullmatch(r"-?0\.\d{3}", printed):
        return abs(float(value) - float(printed)) <= tol, f"{tol:.6f}"
    return value == printed, "exact"


def recounted(got, text, quantity):
    if quantity == "planted_label":
        return got[text, "cores_planted_pass"][0].split("first ")[1]
    if quantity == "controls":
        negative = got[text, "cores_shuffled_pass"][0].endswith("first True")
        planted = got[text, "cores_planted_pass"][0].endswith("first content in the core")
        return "pass" if negative and planted else "FAIL"
    if quantity == "verdict":
        labels = {got[c, "label"][0] for c in ("ZL A", "ZL B", "IT A", "IT B")}
        if any(recounted(got, c, "controls") != "pass" for c in ("ZL A", "ZL B", "IT A", "IT B")):
            return "control-failed"
        return labels.pop() if len(labels) == 1 else "undecided"
    return got[text, quantity][0]


def follows(got):
    """F420's ranges and orderings, read off the recounted cells."""
    v = lambda t, q: float(got[t, q][0])
    voynich, ends = ("ZL A", "ZL B", "IT A", "IT B"), ("crust prefix", "mantle suffix", "crust suffix")
    gap = max(abs(v(f"ZL {l}", s) - v(f"IT {l}", s)) for l in "AB" for s in L.SLOTS)
    yield "IT2a within .006 of ZL, largest slot gap", ".006", f"{gap:.4f}", gap <= 0.0065
    top = [max(L.SLOTS, key=lambda s: v(t, s)) for t in ("ZL A", "IT A")]
    yield "A highest slot", "mantle suffix", "/".join(top), set(top) == {"mantle suffix"}
    yield "B core below both crust ends and the mantle suffix", "yes", "", all(
        v(t, "core") < v(t, e) for t in ("ZL B", "IT B") for e in ends)
    yield "A last two above first two", "yes", "", all(v(t, "last2") > v(t, "first2") for t in ("ZL A", "IT A"))
    yield "Latin Italian German first two above last two", "yes", "", all(
        v(t, "first2") > v(t, "last2") for t in ("Latin", "Italian", "German"))
    yield "Timm above every Voynich cell in every slot", "yes", "", all(
        v("Timm", s) > v(t, s) for t in voynich for s in L.SLOTS)


def texts(got):
    """F420's looser wording, not deciding."""
    v = lambda t, q: float(got[t, q][0])
    ratios = [v("Timm", s) / v(f"ZL {l}", s) for l in "AB" for s in L.SLOTS]
    yield ("Timm about twice the Voynich in every slot (ZL ratios)", "2", f"{min(ratios):.2f}-{max(ratios):.2f}",
           all(1.75 <= r <= 2.25 for r in ratios))
    pages = L.voynich("ZL3b-n.txt", L.REVIEWED)
    for lang in "AB":
        sizes = [len(ws) for lg, _, ws in pages if lg == lang]
        mean, median = sum(sizes) / len(sizes), statistics.median(sizes)
        yield (f"Voynich {lang} words per page, mean and median (F420: ~90-220)", "90-220", f"{mean:.0f} / {median:.0f}",
               80 <= mean <= 240)
    means = [v(t, "words_per_page") for t in ("Latin", "Italian", "German")]
    yield ("Bible words per chapter used (F420: ~500)", "500", " / ".join(f"{m:.0f}" for m in means),
           all(450 <= m <= 550 for m in means))


def main():
    got = {**read("reviewed_voynich.tsv"), **read("reviewed_bible.tsv")}
    blind = {**read("blind_voynich.tsv"), **read("blind_bible.tsv")}
    rows, goal = [], targets()
    for text, quantity, printed, src in goal:
        value = recounted(got, text, quantity)
        tol = got[text, quantity][2] if (text, quantity) in got else None
        ok, shown = judge(value, printed, tol)
        rows.append((f"{text} {quantity}", printed, value, shown, "yes" if ok else "no", "yes",
                     recounted(blind, text, quantity), src))
    f420 = next(n for n, line in enumerate((ROOT / "findings.csv").read_text().splitlines(), 1) if line.startswith("F420,"))
    for deciding, source in (("yes", follows), ("no", texts)):
        for name, printed, value, ok in source(got):
            rows.append((name, printed, value, "as worded", "yes" if ok else "no", deciding, "", f"findings.csv:{f420}"))
    with open(OUT / "checks.csv", "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("name", "T397", "recount", "tolerance", "pass", "deciding", "blind", "source"))
        writer.writerows(rows)

    # unstated steps: which judged values would fail if the step were taken the plan's way
    effects = {}
    for line in (OUT / "effects.tsv").read_text().splitlines():
        step, text, quantity, value = line.split("\t")
        effects.setdefault(step, {})[text, quantity] = value
    with open(OUT / "unstated.csv", "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("step", "reviewed code", "code line", "plan or other choice", "judged values compared",
                         "of which outside tolerance", "largest change", "example"))
        for step, code, where, other in STEPS:
            compared, bad, big = 0, [], 0.0
            for text, quantity, printed, _ in goal:
                changed = effects.get(step, {})
                if quantity == "planted_label" and (text, "cores_planted_pass") in changed:
                    value = changed[text, "cores_planted_pass"].split("first ")[1]
                elif (text, quantity) in changed:
                    value = changed[text, quantity]
                else:
                    continue
                compared += 1
                tol = got[text, quantity][2] if (text, quantity) in got else None
                if not judge(value, printed, tol)[0]:
                    bad.append(f"{text} {quantity} {value} vs {printed}")
                if (text, quantity) in got and re.fullmatch(r"-?\d+\.\d{6}", value):
                    big = max(big, abs(float(value) - float(got[text, quantity][0])))
            writer.writerow((step, code, where, other, compared, len(bad), f"{big:.6f}", bad[0] if bad else ""))
    deciding = [r for r in rows if r[5] == "yes"]
    failed = [r for r in deciding if r[4] == "no"]
    print(f"deciding {len(deciding)}, failed {len(failed)}; text rows {len(rows) - len(deciding)}, "
          f"off {sum(r[4] == 'no' for r in rows if r[5] == 'no')}")
    for r in rows:
        if r[4] == "no":
            print(" FAIL", r[0], r[1], r[2], r[7])
    return 1 if failed else 0


T397, T328 = "scripts/t397_slot_topic.py", "scripts/t328_gap_junction.py"
STEPS = (
    ("loci: all types", "paragraph loci only", f"{T328}:18", "all locus types (plan)"),
    ("fRos kept", "page pattern leaves fRos out", f"{T328}:16", "fRos kept (plan)"),
    ("<~> splits words", "<~> removed with the other tags, so the two sides join", f"{T328}:22", "split (plan)"),
    ("first/last over conforming words only", "all words of 4+ units", f"{T397}:70", "conforming words only"),
    ("Timm # lines counted as text", "# property lines skipped", f"{T397}:84", "counted as text lines (plan)"),
    ("two units joined to one string", "the two units kept as a tuple", f"{T397}:44", "joined string (blind run)"),
    ("Bible: whole file, accents kept", "first 60000 words, accents stripped to a-z", f"{T397}:58-60", "whole file, accents kept (plan)"),
    ("Bible: first 60000 words, accents kept", "accents stripped to a-z", f"{T397}:58", "accents kept"),
    ("Bible: whole file, accents stripped", "stops after the chapter that passes 60000 words", f"{T397}:60", "whole file"),
    ("plant exactly half per page", "each non-empty core replaced with probability .5", f"{T397}:81", "floor(n/2) per page (plan)"),
)

sys.exit(main())
