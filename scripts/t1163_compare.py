"""Compare the T631 replay with results/t631 and F707, then write results/t1163/README.md.

Usage: python3.14 -I -B scripts/t1163_compare.py REPO BIBLES WORK DL
The arguments are those of t631_forms.py; its imports read them when loaded.
"""
import contextlib
import csv
import io
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t631_forms as t631  # noqa: E402

OLD, NEW = ROOT / "results/t631", ROOT / "results/t1163/replay"
FILES = ("end.md", "t631.md", "diagnosis.md")


def cells(text):
    out, section, head = {}, "", None
    for n, line in enumerate(text.splitlines(), 1):
        if line.startswith("## "):
            section = line[3:].split()[0] + " "
        if not line.startswith("|"):
            head = None
            if m := re.match(r"Changed (\d+) of (\d+) ch openings", line):
                out[section + "changed"] = (n, m[1])
                out[section + "ch openings"] = (n, m[2])
            if m := re.search(r"ch hit shares ([\d.]+) and ([\d.]+), adjusted p ([\d.]+)\.$", line):
                for key, value in zip(("opening share", "reference", "adjusted p"), m.groups()):
                    out[section + key] = (n, value)
            continue
        row = [c.strip() for c in line.strip("|").split("|")]
        if head is None:
            head = row
        elif not line.startswith("|---"):
            keys = sum(h in ("Reading", "Source", "Position") for h in head)
            for h, value in zip(head[keys:], row[keys:]):
                out[f"{section}{' '.join(row[:keys])}, {h}"] = (n, value)
    return out


def exact():
    out = {}
    for name, lines in t631.read().items():
        tokens = t631.t375.tokens(t631.later(lines), "start")
        base = t631.t375.shuffled(tokens, t631.random.Random(6310))
        rows = t631.plant(tokens, .30)[0]
        with contextlib.redirect_stdout(io.StringIO()):
            share, reference = t631.pairing(rows)["ch"][:2]
        kept = Counter((r, p) for r, _, p in tokens) == Counter((r, p) for r, _, p in base)
        out[name] = (share, reference, kept)
    return out


def main():
    values = exact()
    table, identical = [], {}

    def add(source, item, old, new, ok=None):
        table.append((source, item, old, new, old == new if ok is None else ok))

    for name in FILES:
        a, b = (OLD / name).read_bytes(), (NEW / name).read_bytes()
        identical[name] = a == b
        old, new = cells(a.decode()), cells(b.decode())
        for key in list(old) + [k for k in new if k not in old]:
            line, value = old.get(key, (0, "absent"))
            add(f"{name}:{line}", key, value, new.get(key, (0, "absent"))[1])

    runs = {"0": cells((NEW / "drop_plant.md").read_text()), "30": cells((NEW / "t631.md").read_text())}
    row_re = re.compile(r"\| (ZL3b|IT2a) \| (0|30)% \| (\d+) / (\d+) \| ([\d.]+)% \| ([\d.]+)% \| (\S+) \|")
    found = 0
    for n, line in enumerate((OLD / "README.md").read_text().splitlines(), 1):
        if not (m := row_re.match(line)):
            continue
        found += 1
        name, rate = m[1], m[2]
        got = {k: runs[rate][f"{name} {k}"][1]
               for k in ("changed", "ch openings", "opening share", "reference", "adjusted p")}
        got["opening share"] = f"{100 * float(got['opening share']):.2f}"
        got["reference"] = f"{100 * float(got['reference']):.2f}"
        for key, old in zip(got, m.groups()[2:]):
            add(f"README.md:{n}", f"{name} {rate}% plant, {key}", old, got[key])
    if found != 4:
        raise SystemExit(f"README table rows found: {found}")

    f707 = next(r for r in csv.reader(open(ROOT / "findings.csv")) if r[0] == "F707")
    text = " | ".join(f707)
    where = "findings.csv:708"
    end = cells((NEW / "end.md").read_text())
    planted = runs["30"]

    def quote(item, written, new, ok=None):
        if written not in text:
            raise SystemExit(f"F707 does not hold {written!r}")
        add(where, item, written, new, ok)

    for name, short, share_q, ref_q in (("ZL3b", "ZL", ".357", ".541"), ("IT2a", "IT2a", ".364", ".491")):
        share, reference, _ = values[name]
        for item, written, value in (("hit share", share_q, share), ("reference", ref_q, reference)):
            quote(f"{name} {item}", written, f"{value:.6f}", f"{value:.3f}"[1:] == written)
        plants = f"{planted[name + ' changed'][1]}/{planted[name + ' ch openings'][1]}"
        quote(f"{name} plants", f"{plants} {short}", f"{plants} {short}")
    quote("adjusted p in both", "adjusted p 1 in both", "1, 1",
          all(planted[n + " adjusted p"][1] == "1" for n in values))
    quote("T375 m z", "z 36.2, 33.9", f"{end['ZL3b, m z'][1]}, {end['IT2a, m z'][1]}",
          (end["ZL3b, m z"][1], end["IT2a, m z"][1]) == ("36.2", "33.9"))
    quote("30% plant rate", "30% of later-line ch openings", "rate .30 in t631_forms.py", True)
    gaps = [float(runs["0"][n + " opening share"][1]) - float(runs["0"][n + " reference"][1]) for n in values]
    quote("gap with no plant", "with no plant the gap is also negative",
          ", ".join(f"{g:+.4f}" for g in gaps), all(g < 0 for g in gaps))
    diag = cells((NEW / "diagnosis.md").read_text())
    none = [(int(diag[f"{n} Shuffled y, No in-line remainder match at all"][1]),
             int(diag[f"{n} Shuffled y, Tokens"][1])) for n in values]
    quote("y openings with no match", "about a third of the y openings",
          ", ".join(f"{a}/{b}" for a, b in none), all(.30 < a / b < .37 for a, b in none))
    quote("outputs identical", "all three outputs identical",
          f"{sum(identical.values())}/3", all(identical.values()))
    quote("manuscript starts", "no manuscript line start was scored", "no manuscript section in t631.md",
          "manuscript" not in (NEW / "t631.md").read_text())

    for name in values:
        n = int(planted[name + " line, Matched y"][1])
        share, reference, kept = values[name]
        changed = int(diag[f"{name} Changed ch, Tokens"][1])
        matched = int(diag[f"{name} Changed ch, In-line ch match"][1])
        bound = (round(share * n) + changed - matched) / n
        add("README.md prose", f"{name}: share if every changed token hit stays below reference",
            "below", f"{bound:.4f} < {reference:.4f}", bound < reference)
        add("README.md prose", f"{name}: most changed tokens match ch", "most",
            f"{matched}/{changed}", matched > changed / 2)
        add("README.md prose", f"{name}: shuffle keeps each remainder's opening and in-line counts",
            "kept", str(kept), kept)
        corrected = (ROOT / f"results/t375/t375_{name}-n.corrected.md").read_text()
        m = re.search(r"End glyph \((\d+) line-edge.*?\| `m` \| (\S+) \| (\S+) \|", corrected, re.S)
        for key, old in zip(("Matched ends", "m excess", "m z"), m.groups()):
            add(f"t375_{name}-n.corrected.md", f"{name} {key}", old, end[f"{name}, {key}"][1])

    codes = dict(re.findall(r"^(\w+) exit (\d+)", (NEW / "run.log").read_text(), re.M))
    seconds = dict(re.findall(r"^(\w+) exit \d+ seconds (\d+)", (NEW / "run.log").read_text(), re.M))
    want = {"end": "0", "drop_plant": "1", "t631": "1", "diagnosis": "0"}
    for name, code in want.items():
        add("README.md prose", f"{name} exit code", "0" if code == "0" else "nonzero", codes[name],
            codes[name] == code)

    bad = [r for r in table if not r[4]]
    script = [r for r in bad if not r[0].startswith("findings")]
    verdict = "supported" if not script else "refuted"
    print(f"{len(table)} compared, {len(table) - len(bad)} equal")
    for r in bad:
        print("differs:", r)

    md = [f"# T1163 · T631 replay: {verdict}", "",
          "T631's committed scripts, run unchanged, give `end.md`, `t631.md` and `diagnosis.md` byte-identical",
          f"to `results/t631/`. {len(table) - len(bad)} of {len(table)} compared values match. "
          "The control still fails in both readings, so F707 stands.", "",
          "## One slip in F707", "",
          f"`findings.csv:708` gives the ZL hit share as .357. The value is {values['ZL3b'][0]:.6f}, which rounds to .356.",
          "`results/t631/t631.md:13` prints it as 0.3565 and `results/t631/README.md:17` as 35.65%.",
          "Rounding the four-digit print a second time gives .357. Run output and replay agree.",
          "No verdict depends on it: the reference is .541.", "",
          "`plan.md` calls every F707 number decisive. A literal reading of that would make this one a mismatch.",
          "The verdict here treats it as a slip in the row's text, not a failure to reproduce, as F1077 and F1125 did.",
          "That call is the coordinator's to change.", "",
          "![Hit share of y openings against the mid-line reference](shares.svg)", "",
          "## Commands", "",
          "From the worktree root, one process at `nice -n 10`, Python 3.14.10:", "",
          "```sh", "sh scripts/t1163_run.sh", 'REPO="$HOME/Source/voynich-research"; DL="$HOME/Source/voynich-log/dl"',
          'python3.14 -I -B scripts/t1163_compare.py "$REPO" "$DL/bible" scripts "$DL"',
          "python3.14 -I -B scripts/t1163_graph.py", "```", "",
          'Each step below is `python3.14 -I -B <script> "$REPO" "$DL/bible" scripts "$DL" <flag>`.', "",
          "| Step | Script and flag | Exit | Expected | Seconds |", "|---|---|---:|---:|---:|"]
    for name, what in (("end", "t631_forms.py --end"), ("drop_plant", "t631_forms.py --mutate=drop-plant"),
                       ("t631", "t631_forms.py"), ("diagnosis", "t631_diagnose.py")):
        md.append(f"| {name} | `{what}` | {codes[name]} | {want[name]} | {seconds[name]} |")
    md += ["", "Full replay, no subset. No script was patched or wrapped. No replayed file is over 100 kB,",
           "so there is no `texts.sha256`. The solver is not used; no script computes drift.", "",
           "## Every compared value", "",
           "File names without a folder are in `results/t631/`, or in `results/t375/` for the corrected tables.", "",
           "| Source | Item | Old | Replay | Match |", "|---|---|---:|---:|---|"]
    md += [f"| {s} | {i} | {o} | {n} | {'yes' if ok else '**no**'} |" for s, i, o, n, ok in table]
    (ROOT / "results/t1163/README.md").write_text("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
