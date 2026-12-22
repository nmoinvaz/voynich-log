"""T796: per-finding table of logged, reproduced (logged-era reader) and current values, with each finding's own rule applied.
Reads results/t796/raw/{discard,current}/ and the logged result files. Writes results/t796/tables.md and calls.csv. Reruns nothing."""
import csv
import re
from pathlib import Path

R = Path(__file__).resolve().parent.parent / "results"
RAW = R / "t796/raw"


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def section(text, head, stop="\n## "):
    i = text.index(head)
    j = text.find(stop, i + len(head))
    return text[i:j if j > 0 else len(text)]


def table(text, head, stop="\n## "):
    return [cells(l) for l in section(text, head, stop).splitlines() if l.startswith("|") and not l.startswith("|---")][1:]


def num(s):
    return float(re.sub(r"[^\d.\-]", "", s.split("(")[0]) or "nan")


def read(kind, name):
    if kind == "logged":
        return (R / f"{name[1]}.md").read_text()
    return (RAW / kind / f"{name[0]}.md").read_text()


F = {}


def f050(t):
    rows = {r[0]: r for r in table(t, "| Text", stop="\n\n")}
    row = lambda k: rows[k]
    v = {k: num(row(k)[5]) for k in ("Voynich A", "Voynich B")}
    langs = [num(row(k)[5]) for k in rows if "8-word" in k]
    ok = all(x < 50 for x in v.values()) and all(x >= 80 for x in langs)
    return f"A {v['Voynich A']:.0f}%, B {v['Voynich B']:.0f}%; within A {row('Voynich A')[2]}, B {row('Voynich B')[2]}; languages {min(langs):.0f}-{max(langs):.0f}%", "supported" if ok else "changed"


def f095(t):
    rows = table(t, "| Text", stop="\n\n")
    d = {r[0]: r for r in rows}
    chant = [num(d[k][6]) for k in ("Chant, word", "Chant, syllable", "Chant, neume")]
    verdict = "refuted" if all(x >= 70 for x in chant) else "shares" if all(x <= 30 for x in chant) else "undecided"
    return f"Voynich A {d['Voynich A'][6].split()[0]}, B {d['Voynich B'][6].split()[0]}; chant {chant[0]:.0f}/{chant[1]:.0f}/{chant[2]:.0f}%", verdict


def lag_rows(t, head):
    return [r for r in table(t, head) if r[0].startswith("Voynich")]


def f106(t):
    rows = table(t, "## T109")
    dante = [r for r in rows if r[0].startswith("Dante") and r[1] == "2"][0]
    vo = [r for r in rows if r[0].startswith("Voynich")]
    rat = [(r[0], r[1], num(r[4]), num(r[5])) for r in vo]
    verdict = "rhyme-like" if any(x[2] >= 1.3 and x[3] < 0.01 for x in rat) else "refuted" if all(x[2] < 1.1 for x in rat) else "undecided"
    if num(dante[4]) < 1.5: verdict = "control-failed"
    s = "; ".join(f"{x[0][-1]}{x[1]} {x[2]:.2f}x p {x[3]:.3f}" for x in rat)
    return f"Dante lag 2 {dante[4]}x; {s}", verdict


def f112(t):
    rows = [r for r in table(t, "## T115") if r[0].startswith("Voynich")]
    rat = [(r[0], num(r[4]), num(r[5])) for r in rows]
    verdict = "assonance-like" if any(x[1] >= 1.2 and x[2] < 0.01 for x in rat) else "refuted" if all(x[1] < 1.1 for x in rat) else "undecided"
    return "; ".join(f"{x[0][-1]} {x[1]:.2f}x p {x[2]:.3f}" for x in rat), verdict


def f119(t):
    rows = table(t, "## T122")
    allk, wo = num(rows[0][2]), num(rows[1][2])
    verdict = "explained" if wo >= 50 else "not explained" if wo <= 20 else "undecided"
    return f"all lines {rows[0][2]} ({rows[0][1]} pairs); without adjusted ends {rows[1][2]} ({rows[1][1]})", verdict


def f125(t):
    rows = [r for r in table(t, "## T128") if r[0].startswith("Voynich")]
    rat = [(r[0][-1], r[1], num(r[4]), num(r[5])) for r in rows]
    verdict = "custos-like" if any(x[2] >= 1.5 and x[3] < 0.01 for x in rat) else "refuted" if all(x[2] < 1.1 for x in rat) else "undecided"
    return "; ".join(f"{x[0]} {'glyph' if 'last glyph' in x[1] else 'word'} {x[2]:.2f}x p {x[3]:.3f}" for x in rat), verdict


def f138(t):
    rows = table(t, "## T140")
    kept = [num(r[4]) for r in rows]; last = [num(r[3]) for r in rows]
    verdict = "song-like" if any(k <= 30 and l >= 1.0 for k, l in zip(kept, last)) else "not song-like" if all(k >= 60 for k in kept) else "undecided"
    return f"Latin kept {rows[0][4]}, last {rows[0][3]}; Hebrew kept {rows[1][4]}, last {rows[1][3]}", verdict


def f150(t):
    out, support = [], False
    for h in ("## 2a.", "## 2b."):
        rows = table(t, h)
        pairs = {}
        for r in rows:
            if r[0].startswith("title"): last = r
            elif r[0].startswith("mid-line"):
                title, mid = num(last[2]), num(r[2]); ordinary = num(last[3])
                pairs[last[0].replace("title words opening ", "")] = (title, mid, ordinary)
            elif r[0].startswith("(title"):
                title, mid, ordinary = pairs[last[0].replace("title words opening ", "")]
                if ordinary - title <= 10 and title > mid and num(r[2]) < 0.01: support = True
        d = pairs["p/f, drop it"]
        out.append(f"{h[3:5]} drop p/f title {d[0]:.1f}% vs mid-line {d[1]:.1f}%, ordinary {d[2]:.1f}%")
    rec = [r for r in table(t, "## 3.") if r[0].startswith("Voynich")][0]
    return "; ".join(out) + f"; herbal recurrence {rec[2]} ({rec[3]} dropped)", "supported" if support else "refuted"


JOBS = [("F050", "T056", "t056_edge_lines", "t056", f050, "supported"),
        ("F095", "T098", "t095_100_battery", "t095_100", f095, "refuted"),
        ("F106", "T109", "t109_112", "t109_112", f106, "undecided"),
        ("F112", "T115", "t113_116", "t113_116", f112, "refuted"),
        ("F119", "T122", "t117_122", "t117_122", f119, "refuted"),
        ("F125", "T128", "t127_129_092", "t127_129_092", f125, "undecided"),
        ("F138", "T140", "t138_141", "t138_141", f138, "undecided"),
        ("F150", "T154", "t154_initials", "t154", f150, "refuted")]
out = ["| Finding | Task | Reading | Values | Rule's call |", "|---|---|---|---|---|"]
calls = []
for fid, task, script, logged, fn, label in JOBS:
    vals = {}
    for kind in ("logged", "discard", "current"):
        text = read(kind, (script, logged))
        vals[kind] = fn(text)
        out.append(f"| {fid} | {task} | {kind} | {vals[kind][0]} | {vals[kind][1]} |")
    same = vals["discard"][0] == vals["logged"][0]
    calls.append([fid, task, label, int(same), vals["discard"][1], vals["current"][1], int(vals["current"][1] != vals["discard"][1]),
                  int(vals["current"][0] != vals["discard"][0])])
(R / "t796/tables.md").write_text("\n".join(out) + "\n")
with open(R / "t796/calls.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["id", "task", "logged_label", "discard_matches_logged_values", "call_discard", "call_current", "verdict_changes", "numbers_change"])
    w.writerows(calls)
print("\n".join(out))
print(); print("\n".join(",".join(map(str, c)) for c in calls))
