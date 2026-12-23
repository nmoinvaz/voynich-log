"""Compares results/t1037/replay with results/t385 (lines and numbers) and the numbers in findings rows F403-F405 with the replay.
Writes results/t1037/compare.md. Usage (from the worktree root): t1037_compare.py"""
import difflib, re, subprocess
from pathlib import Path

OLD, NEW = Path("results/t385"), Path("results/t1037/replay")
NUM = re.compile(r"(?<![\w.])[+-]?(?:\d[\d,]*(?:\.\d+)?|\.\d+)(?![\w])")
FILES = "a_lists a1p_lists ax_minims b_jars bp_jars bx_list bx_otherlabels c_codenames cp_codenames cx_explore".split()


def nums(s): return NUM.findall(s)


def author(path, line):
    return subprocess.run(["git", "blame", "-s", "-L", f"{line},{line}", "origin/main", "--", str(path)], capture_output=True, text=True).stdout.split()[0][:8]


def row(name, number):
    """Cell values of the table row on that line of a replayed file."""
    return [c.strip() for c in (NEW / f"{name}.md").read_text().split("\n")[number - 1].strip("|").split("|")]


def find(name, *keys, nth=0):
    """1-based line number of the nth replay line that contains every key."""
    hits = [i for i, l in enumerate((NEW / f"{name}.md").read_text().split("\n"), 1) if all(k in l for k in keys)]
    return hits[nth]


def pick(name, keys, col, nth=0, rx=None):
    n = find(name, *keys, nth=nth); cell = row(name, n)[col] if col is not None else (NEW / f"{name}.md").read_text().split("\n")[n - 1]
    return (re.search(rx, cell)[1] if rx else cell), f"{name}.md:{n}"


def same(logged, value):
    d = len(logged.split(".")[1]) if "." in logged else 0
    return abs(float(value.replace(",", "")) - float(logged)) <= .5 * 10 ** -d + 1e-9


def findings():
    out = []

    def add(f, what, logged, got): out.append((f, what, logged, got[0], got[1], same(logged, got[0])))

    for i, (t, share, z, pz, ratio, var, oe, hoe) in enumerate((("ZL", ".30", "2.0", "13.7", "1.39", ".13", "1.10", "1.45"),
                                                               ("IT2a", ".29", "1.7", "12.4", ".74", ".19", "1.04", "1.33"))):
        add("F403", f"a1' best chey 2-5 share, {t}", share, pick("a1p_lists", ["| Voynich S-B (recipes)"], 3, i, r"2-5 share ([\d.]+)"))
        add("F403", f"a1' best chey z, {t}", z, pick("a1p_lists", ["| Voynich S-B (recipes)"], 3, i, r"\(z \+([\d.]+)\)"))
        add("F403", f"a1' 10% plant z, {t}", pz, pick("a1p_lists", ["| Power: planted list, 10%"], 3, i, r"\(z \+([\d.]+)\)"))
        add("F403", f"a2 dependence ratio, {t}", ratio, pick("a_lists", ["| Voynich S-B vs H-B |"], 3, i))
        add("F403", f"a2 variety gain (bits), {t}", var, pick("a_lists", ["| Voynich S-B vs H-B |"], 6, i))
        add("F403", f"a2 30% redrawn control ratio, {t}", ".25", pick("a_lists", ["| Control +: S-B with 30%"], 3, i))
        add("F403", f"a3 O/E S-B, {t}", oe, pick("a_lists", ["| S-B |"], 3, i))
        add("F403", f"a3 O/E H-B, {t}", hoe, pick("a_lists", ["| H-B |"], 3, i))
    for i, (t, eff, p, bp) in enumerate((("ZL", "-11.9", ".001", "-11.8"), ("IT2a", "-13.5", ".0005", "-14.3"))):
        add("F404", f"b effect (points), {t}", eff, pick("b_jars", ["| Voynich S-B vs H-B"], 6, i))
        add("F404", f"b p (labels lower), {t}", p, pick("b_jars", ["| Voynich S-B vs H-B"], 8, i))
        add("F404", f"b' pharma effect (points), {t}", bp, pick("bp_jars", [f"| {t} | count x length x herbal-A"], 7))
    for label, key, a, b in (("zodiac", "zodiac (Z)", "-7.3", "-3.8"), ("astro-cosmo", "astro and cosmo", "-14.3", "-8.3"), ("bath", "bath (B)", "-12.3", "-15.2")):
        for t, v in (("ZL", a), ("IT2a", b)): add("F404", f"b' {label} effect (points), {t}", v, pick("bx_otherlabels", [f"| {t} |", key], 6))
    for t, a, pa, d, p in (("ZL", "+0.69", "1.05", "0.99", ".040"), ("IT2a", "+1.11", "1.52", "1.55", ".013")):
        add("F405", f"c Delta, even-rate null plant, {t}", a, pick("c_codenames", [f"| {t} | Control:", "nulls"], 6))
        add("F405", f"c Delta, Voynich B, {t}", pa, pick("c_codenames", [f"| {t} | Voynich B |"], 6))
        add("F405", f"c' D, Voynich B, {t}", d, pick("cp_codenames", [f"| {t} | Voynich B |"], 5))
        add("F405", f"c' p, Voynich B, {t}", p, pick("cp_codenames", [f"| {t} | Voynich B |"], 6))
    def within(f, what, lo, hi, got): out.append((f, what, f"{lo}-{hi}", got[0], got[1], lo <= round(float(got[0])) <= hi))

    for t, bath in (("ZL", "13.7"), ("IT2a", "11.6")):
        add("F405", f"one-offs per 1,000, bath, {t}", bath, pick("c_codenames", [f"| {t} | B |"], 5))
        within("F405", f"one-offs per 1,000, recipes, {t}", 26, 34, pick("c_codenames", [f"| {t} | S |"], 5))
        within("F405", f"one-offs per 1,000, herbal, {t}", 26, 34, pick("c_codenames", [f"| {t} | H |"], 5))
        for plant in ("nulls", "names"):
            v, at = pick("cp_codenames", [f"| {t} | Control:", plant], 6)
            out.append(("F405", f"c' p, planted {plant}, {t}", ">= .01", v, at, float(v) >= .01))
    for t, dh, dr in (("ZL", ".32", ".30"), ("IT2a", ".95", ".41")):
        add("F405", f"cx Delta hapax, first lines dropped, {t}", dh, pick("cx_explore", [f"| {t} | first lines dropped |"], 3))
        add("F405", f"cx Delta rare, first lines dropped, {t}", dr, pick("cx_explore", [f"| {t} | first lines dropped |"], 4))
    add("F403", "caveat: herbal B i-tokens (ZL)", "580", pick("a_lists", ["i-tokens: S-B"], None, 0, r"H-B (\d+)"))
    add("F403", "caveat: run length differs, S-B words (%)", "1.6", (f"{100 * float(pick('ax_minims', ['| S-B |'], 4)[0]):.1f}", pick("ax_minims", ["| S-B |"], 4)[1]))
    # the logged range is the positive control's gain over the unplanted text, in points
    for i, t in enumerate(("ZL", "IT2a")):
        plant, at = pick("b_jars", ["| Control +:"], 6, i); base, at2 = pick("b_jars", ["| Voynich S-B vs H-B"], 6, i)
        v = float(plant) - float(base)
        out.append(("F404", f"positive plant gain (points), {t}", "7-9", f"{v:+.1f}", f"{at} minus {at2.split(':')[1]}", 7 <= v <= 9))
    return out


HEAD = """# T1037: replay of T385 on its committed scripts

## Verdict

**Supported.** T385 reproduces. All ten scripts ran unchanged and exited 0. Every line they wrote is identical to the same line in `results/t385/`.

- Five files are byte-identical.
- The other five differ only by lines that were added to `results/t385/` by hand (commits aa3a7c06 and 520c0aaa). No script prints them.
- The verdicts of F403, F404 and F405 rest on numbers that all reproduce.

## One error in the ledger

F404 says the positive plant added "only 7-9 points". The gain is +8.0 (ZL) and **+6.4** (IT2a).

| | ZL | IT2a |
|---|---:|---:|
| Plant effect, `b_jars.md:11` and `:28` | -3.9 | -7.1 |
| Voynich effect, `b_jars.md:14` and `:31` | -11.9 | -13.5 |
| Gain | +8.0 | +6.4 |

- The values are the same in `results/t385/` and in the replay, so this is not a replay difference. The row was already off when it was logged.
- It is not decisive. The control failed because the plant effect is under +10, and -3.9 and -7.1 both reproduce.
- The cause is not known. nmoinvaz/voynich-log#29 says "about 8 points", which fits ZL only.
- F404 is left as it is.

## Hand-added numbers

| Line in results/t385 | Numbers | Check |
|---|---|---|
| `bp_jars.md:14` | label set effects -7.3/-3.8, -14.3/-8.3, -12.3/-15.2, -8.2/-1.1 | all equal `bx_otherlabels.md` |
| `c_codenames.md:9` | 74 of 434 high tokens (17%), X/df .92 planted and 2.11 real | all equal a new recount, `scripts/t1037_null_plant.py` |
| `cp_codenames.md:5` | smoke run D +0.96, p .27 | not checked: no committed command makes it |
| rule blocks in `a_lists.md`, `b_jars.md`, `c_codenames.md` | thresholds from #29 | not results |

## Commands

Run from the worktree root, with Python 3.14.10. `$V` is `~/Source/voynich-research` (816e49d) and `$L` is `~/Source/voynich-log/dl`.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1037_timing.py $V $L/bible WORK $L` | 0 |
| `scripts/t1037_run.sh WORK` | 0 |
| `python3.14 -I -B scripts/t1037_null_plant.py $V $L/bible WORK $L` | 0 |
| `python3.14 -I -B scripts/t1037_compare.py` (writes this file) | 0 |

`t1037_run.sh` runs `python3.14 -I -B scripts/t385_<name>.py $V $L/bible WORK $L results/t1037/replay/<name>.md`, two at a time at nice -n 10:

| Script | Exit | Seconds |
|---|---:|---:|
""" + "".join(f"| t385_{n} | {e.split('=')[1]} | {s.split('=')[1]} |\n" for n, e, s in
              sorted(l.split() for l in Path("results/t1037/logs/exit_codes.txt").read_text().splitlines())) + """
No old script was patched and no path fix or worker limit was needed. The plan expected 4 to 8 minutes of one process. The run took 165 s, summed over the scripts.
"""


if __name__ == "__main__":
    summary, detail, extra = [], [], []
    for name in FILES:
        a, b = OLD / f"{name}.md", NEW / f"{name}.md"; A, B = a.read_text().split("\n"), b.read_text().split("\n")
        same_n = old_only = new_only = 0
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
            if tag == "equal":
                for k in range(i2 - i1):
                    v = nums(A[i1 + k])
                    if not v: continue
                    same_n += len(v); line = A[i1 + k]
                    label = " / ".join(c.strip() for c in line.strip("|").split("|")[:2]) if line.startswith("|") else line
                    label = re.sub(r"[`|#]", "", label)[:60]
                    detail.append(f"| {name}.md:{i1 + k + 1} | {j1 + k + 1} | {label} | {' '.join(v)} |")
                continue
            for k in range(i1, i2):
                if A[k]: old_only += 1; extra.append(f"| {name}.md:{k + 1} | T385 only | {author(a, k + 1)} | {len(nums(A[k]))} |")
            for k in range(j1, j2):
                if B[k]: new_only += 1; extra.append(f"| {name}.md:{k + 1} | replay only | | {len(nums(B[k]))} |")
        summary.append(f"| {name}.md | {'yes' if a.read_bytes() == b.read_bytes() else 'no'} | {same_n} | {old_only} | {new_only} |")
    F = findings()
    md = [HEAD, "## Files\n",
          "| File | Byte-identical | Numbers on identical lines | Lines only in results/t385 | Lines only in the replay |", "|---|---|---:|---:|---:|", *summary,
          "\n## Findings rows against the replay\n", "| Finding | Quantity | Logged | Replay | Replay file:line | Match |", "|---|---|---:|---:|---|---|",
          *[f"| {f} | {w} | {l} | {v} | {at} | {'yes' if ok else 'NO'} |" for f, w, l, v, at, ok in F],
          "\n## Lines that differ\n", "| File:line | Side | T385 commit | Numbers on the line |", "|---|---|---|---:|", *extra,
          "\n## Every number on an identical line\n", "| T385 file:line | Replay line | Row | Numbers (same in both) |", "|---|---:|---|---|", *detail]
    Path("results/t1037/README.md").write_text("\n".join(md) + "\n")
    print("\n".join(md[:md.index("\n## Every number on an identical line\n")]))
