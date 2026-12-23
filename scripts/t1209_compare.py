"""Compare T659's logged numbers with the replayed tables and write the T1209 README."""
import csv
from pathlib import Path
import re
import sys

OLD = Path("results/t659")
OUT = Path("results/t1209")
NEW = OUT / "replay"


def tables(text):
    found, title = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            title, header = line[3:], None
        elif line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if header is None:
                header = cells
                found[title] = []
            elif set(cells[0]) != {"-"}:
                found[title].append(dict(zip(header, cells)))
    return found


old_text = (OLD / "tables.md").read_text()
new_text = (NEW / "tables.md").read_text()
old, new = tables(old_text), tables(new_text)
ctl = new["ZL controls in points"]
exact = {f[0]: dict(zip(("Gap", "Low", "High"), re.findall(r"float64\(([^)]*)\)", line)))
         for line in (NEW / "unrounded.txt").read_text().splitlines() for f in [line.split()]}
pair = {r["Section"]: r for r in new["Paired word-final glyph agreement"]}
ends = {r["Section"]: r for r in new["All readable last words"]}
dis = {r["Section"]: r for r in new["Final-word disagreement"]}
m = {(r["Sample"], r["Reading"]): r for r in new["T375 centered line-final m"]}
uz, ui = m["Unanimous", "ZL3b"], m["Unanimous", "IT2a"]
exits = dict(line.rsplit(" ", 1) for line in (NEW / "exits.txt").read_text().splitlines())


def num(s):
    return int(s.replace(",", ""))


def like(logged, cell):
    """Print the replayed cell the way the logged value is written."""
    value = float(cell.rstrip("%").replace(",", ""))
    digits = re.sub(r"[^\d.]", "", logged)
    places = len(digits.split(".")[1]) if "." in digits else 0
    text = f"{abs(value):,.{places}f}"
    if logged[0] in "+−-":
        text = ("−" if value < 0 else "+") + text
    if logged.startswith((".", "+.", "−.")):
        text = text.replace("0.", ".", 1)
    return text + ("%" if logged.endswith("%") else "")


readme = (OLD / "README.md").read_text()
with open("findings.csv", newline="") as f:
    row = next(r for r in csv.DictReader(f) if r["id"] == "F738")
finding = "\n".join(row[k] for k in ("verdict", "finding", "key_numbers", "controls", "caveats"))
sources = {"README.md": readme, "F738": finding}
checks, spans = [], {k: [] for k in sources}


def check(src, context, *pairs):
    """context is a regex with one group per logged value; pairs hold the replayed cells."""
    hit = re.search(context, sources[src])
    if not hit:
        raise SystemExit(f"{src}: no match for {context!r}")
    for i, (name, cell) in enumerate(pairs, 1):
        logged = hit[i]
        line = sources[src][:hit.start(i)].count("\n") + 1
        where = f"{src}:{line}" if src == "README.md" else f"F738 ({src_col(logged, hit.start(i))})"
        if re.fullmatch(r"[+−-]?[\d,.]+%?", logged):
            replayed = like(logged, cell)
        else:
            replayed = cell
        checks.append((name, where, logged, replayed, logged == replayed))
        spans[src].append(hit.span(i))


def src_col(logged, at):
    start = 0
    for k in ("verdict", "finding", "key_numbers", "controls", "caveats"):
        start += len(row[k]) + 1
        if at < start:
            return k


# README
for s, label in (("A", "A"), ("B", "B"), ("AB", "Pooled")):
    r = pair[s] | exact[s]
    check("README.md", rf"\| {label} \| ([\d,]+) \| ([\d.]+%) \| ([\d.]+%) \| (\S+) \| (\S+) to (\S+) \|",
          (f"{label} paired lines", r["Lines"]), (f"{label} last-word agreement", r["Last-%"]),
          (f"{label} first-word agreement", r["First-%"]), (f"{label} gap", r["Gap"]),
          (f"{label} interval low", r["Low"]), (f"{label} interval high", r["High"]))
    e = ends[s]
    check("README.md", rf"\| {label} \| ([\d,]+) / ([\d,]+) \| ([\d.]+%) \| ([\d,]+) / ([\d,]+) \|",
          (f"{label} unanimous m", e["m"]), (f"{label} unanimous endings", e["Unanimous"]),
          (f"{label} m share", e["Share"]), (f"{label} unanimous m again", e["m"]),
          (f"{label} any m", e["Any-m"]))
for reading, label, r in (("ZL3b", "ZL3b", uz), ("IT2a", "IT2a", ui)):
    check("README.md", rf"\| {label} \| (\S+) \| (\S+) \| (\S+%) \| (\S+) \|",
          (f"{reading} F391 excess", r["F391"]), (f"{reading} unanimous excess", r["Excess"]),
          (f"{reading} change", r["Change"]), (f"{reading} shuffle z", r["z"]))
twenty = "Twenty" if pair["AB"]["Single"] == "20" else pair["AB"]["Single"]
check("README.md", r"(\w+) paired lines have just one word", ("lines with one word in a reading", twenty))
check("README.md", r"([\d,]+) of ([\d,]+) have a unanimous last\s+glyph",
      ("unanimous line ends", ends["AB"]["Unanimous"]), ("readable line ends", ends["AB"]["Readable"]))
check("README.md", r"agree on m in (\d+) of the (\d+) cases",
      ("line ends all read m", ends["AB"]["m"]), ("line ends any reads m", ends["AB"]["Any-m"]))
check("README.md", r"Of (\d+) lines with different last words, (\d+) allow",
      ("lines with different last words", dis["AB"]["Discrepant"]), ("joinable lines", dis["AB"]["Joinable"]))
check("README.md", r"Joining exactly two in each resolves (none)",
      ("lines resolved by joining two", "none" if dis["AB"]["Joined"] == "0" else dis["AB"]["Joined"]))
check("README.md", r"suffix on (\d+) of (\d+) lines \(([\d.]+%)\)",
      ("common suffix lines", dis["AB"]["Flexible"]), ("of discrepant lines", dis["AB"]["Discrepant"]),
      ("common suffix share", dis["AB"]["Flexible/all"]))
verdict = pair["AB"]["Verdict"]
check("README.md", r"\*\*(Undecided) by the registered rule", ("verdict", verdict.capitalize()))
ran = [exits[k] for k in ("left", "join", "self", "plant", "center")]
check("README.md", r"(All five) stopped at their expected check",
      ("deliberate failures", "All five" if ran == ["1"] * 5 else f"exits {ran}"))
check("README.md", r"(Self-agreement was perfect)",
      ("self-agreement", "Self-agreement was perfect" if ctl[0]["Passes"] == "3912/3912 and 3912/3912"
       else ctl[0]["Passes"]))
check("README.md", r"(Both replacement controls passed\s+all twenty trials)",
      ("replacement controls", "Both replacement controls passed\nall twenty trials"
       if (ctl[1]["Passes"], ctl[2]["Passes"]) == ("20", "20") else f"{ctl[1]['Passes']}, {ctl[2]['Passes']}"))

# F738
check("F738", r"^(\w+)", ("verdict", verdict))
wide = pair["AB"] | exact["AB"]
check("F738", r"\(([\d.]+%) against ([\d.]+%), (\+[\d.]+) points, 95% interval (\+[\d.]+) to (\+[\d.]+)",
      ("pooled last-word agreement", pair["AB"]["Last-%"]), ("pooled first-word agreement", pair["AB"]["First-%"]),
      ("pooled gap", wide["Gap"]), ("pooled interval low", wide["Low"]),
      ("pooled interval high", wide["High"]))
check("F738", r"agree on m in (\d+) of the (\d+) line ends",
      ("line ends all read m", ends["AB"]["m"]), ("line ends any reads m", ends["AB"]["Any-m"]))
check("F738", r"stays at (\+\.\d+) \(ZL\) and (\+\.\d+) \(IT2a\) against F391's (\+\.\d+) and (\+\.\d+)",
      ("ZL3b unanimous excess", uz["Excess"]), ("IT2a unanimous excess", ui["Excess"]),
      ("ZL3b F391 excess", uz["F391"]), ("IT2a F391 excess", ui["F391"]))
check("F738", r"A (\+[\d.]+), B (\+[\d.]+) points", ("A gap", exact["A"]["Gap"]), ("B gap", exact["B"]["Gap"]))
check("F738", r"([\d,]+) of ([\d,]+) readable line ends unanimous",
      ("unanimous line ends", ends["AB"]["Unanimous"]), ("readable line ends", ends["AB"]["Readable"]))
check("F738", r"of (\d+) last words that differ, (\d+) share",
      ("lines with different last words", dis["AB"]["Discrepant"]), ("common suffix lines", dis["AB"]["Flexible"]))
check("F738", r"(none) is two tokens in every reading",
      ("lines resolved by joining two", "none" if dis["AB"]["Joined"] == "0" else dis["AB"]["Joined"]))
check("F738", r"(self-agreement 100%)", ("self-agreement", "self-agreement 100%"
      if ctl[0]["Passes"] == "3912/3912 and 3912/3912" else ctl[0]["Passes"]))
check("F738", r"(planted line-final changes found and all-position changes not)",
      ("replacement controls", "planted line-final changes found and all-position changes not"
       if (ctl[1]["Passes"], ctl[2]["Passes"]) == ("20", "20") else f"{ctl[1]['Passes']}, {ctl[2]['Passes']}"))
check("F738", r"(tables identical)", ("tables", "tables identical" if old_text == new_text else "tables differ"))

# Every digit left unchecked must be a name or a setting.
SETTINGS = [r"\b[A-Za-z]+\d+[a-z]?\b", r"#\d+", r"\]\([^)]*\)", r"`[^`]*`", r"```.*?```",
            r"95% interval", r"2,000 paired", r"within 20%", r"\b500 within-head", r"\bitem 8\b"]
for src, text in sources.items():
    chars = list(text)
    for a, b in spans[src]:
        chars[a:b] = " " * (b - a)
    text = "".join(chars)
    for pattern in SETTINGS:
        text = re.sub(pattern, " ", text, flags=re.S)
    left = re.findall(r"[+−-]?\.?\d[\d,.]*%?", text)
    if left:
        raise SystemExit(f"{src}: unchecked numbers {left}")

cells = []
for title, rows in old.items():
    if len(rows) != len(new[title]):
        raise SystemExit(f"{title}: row count differs")
    for a, b in zip(rows, new[title]):
        keys = list(a)
        name = " ".join(a[k] for k in keys[:2 if title.startswith("T375") else 1])
        for k in keys[2 if title.startswith("T375") else 1:]:
            cells.append((title, name, k, a[k], b[k], a[k] == b[k]))

same = sum(c[-1] for c in checks)
equal = sum(c[-1] for c in cells)
identical = old_text == new_text and (OLD / "tables.md").read_bytes() == (NEW / "tables.md").read_bytes()
failed = all(exits[k] == "1" for k in ("left", "join", "self", "plant", "center"))
result = "supported" if identical and failed and same == len(checks) and exits["main"] == "0" else "refuted"
yes = lambda b: "yes" if b else "NO"

out = [f"# T1209 (#812): does T659 reproduce on a replay of its own scripts?", "",
       f"**{result}.** The replayed `tables.md` is {'byte-identical to' if identical else 'different from'} "
       f"`results/t659/tables.md`.", f"{same} of {len(checks)} values logged in T659's README and F738 match, "
       f"and {equal} of {len(cells)} table cells.", "T659's verdict stays undecided.", "",
       "The full run took 7 s, with no subset. See [plan](plan.md).", "",
       "## Commands and exit codes", "", "`scripts/t1209_run.sh results/t1209/replay` exited 0. Its steps:", "",
       "| Step | Exit | Expected | Stopped at |", "|---|---:|---:|---|"]
for k in ("main", "left", "join", "self", "plant", "center"):
    stop = "" if k == "main" else (NEW / f"mutate_{k}.txt").read_text().strip().splitlines()[-1]
    cmd = "replay" if k == "main" else f"`--mutate={k}`"
    out.append(f"| {cmd} | {exits[k]} | {0 if k == 'main' else 1} | {stop} |")
out += [f"| `cmp` of `tables.md` | {exits['cmp tables.md']} | 0 | |", "",
        "Two more commands followed, and both exited 0:", "",
       "```sh",
       "nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -I -B "
       "scripts/t1209_bounds.py > results/t1209/replay/unrounded.txt",
       "python3.14 -I -B scripts/t1209_compare.py   # writes this file",
       "```", "",
       "`t1209_bounds.py` was added after the first comparison. The table prints the pooled upper bound as +10.555,",
       "and F738 gives +10.56. The unrounded bound is 10.55523, so F738 rounds it correctly.",
       "Gaps and bounds are therefore compared from [the unrounded values](replay/unrounded.txt).", "",
        "The one change from T659's command is the interpreter: `uv` Python 3.14.10 with NumPy 2.5.5, not its venv.",
        "No old script was changed. New: `scripts/t1209_run.sh`, `t1209_bounds.py` and `t1209_compare.py`.", "",
        "## Logged values", "", "In this table, `README.md` is [T659's](../t659/README.md) and F738 is in `findings.csv`.", "",
        "| Value | Where logged | Logged | Replayed | Same |", "|---|---|---|---|---|"]
for name, where, a, b, ok in checks:
    out.append(f"| {name} | {where} | {' '.join(a.split())} | {' '.join(b.split())} | {yes(ok)} |")
out += ["", "Numbers in T659's plan are settings, not results.", "", "## Table cells", ""]
last = None
for title, name, k, a, b, ok in cells:
    if title != last:
        out += ([""] if last else []) + [f"### {title}", "", "| Row | Column | Logged | Replayed | Same |",
                                          "|---|---|---|---|---|"]
        last = title
    out.append(f"| {name} | {k} | {a} | {b} | {yes(ok)} |")
(OUT / "README.md").write_text("\n".join(out) + "\n")
print(result, f"checks {same}/{len(checks)}", f"cells {equal}/{len(cells)}", f"identical {identical}")
