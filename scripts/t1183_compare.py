"""T1183: compare the T778 replay with results/t778, its README and plan, and F870. Writes compare.csv.gz, files.csv and quoted.md."""
import csv
import gzip
import io
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT / "results/t778"
NEW = ROOT / "results/t1183/replay"
OUT = ROOT / "results/t1183"
NAMES = ("ZL3b", "IT2a")


def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, f"{path}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, f"{path}/{i}")
    else:
        yield path, x


def cells(text):
    for n, line in enumerate(text.splitlines(), 1):
        if line.startswith("|") and not set(line) <= set("|-: "):
            for i, c in enumerate(line.strip("|").split("|")):
                yield f"line {n} col {i + 1}", c.strip()


def scrub(name, text):
    if name.startswith("fixture_"):
        text = re.sub(r'File "[^"]*", line \d+', "File X", text)
    if name.startswith("done."):
        text = re.sub(r" \d\d:\d\d:\d\d$", "", text.strip())
    return text


values, files = [], []
for old in sorted(OLD.iterdir()):
    if old.name in ("README.md", "plan.md"):
        continue
    new = NEW / old.name
    if not new.exists():
        files.append((old.name, "missing"))
        continue
    a, b = old.read_bytes(), new.read_bytes()
    if a == b:
        files.append((old.name, "byte-identical"))
    elif scrub(old.name, a.decode()) == scrub(old.name, b.decode()):
        files.append((old.name, "same but clock time" if old.name.startswith("done.") else "same but traceback path and line"))
    else:
        files.append((old.name, "DIFFERS"))
    if old.suffix == ".json":
        x, y = dict(leaves(json.loads(a))), dict(leaves(json.loads(b)))
        values += [(old.name, k, x.get(k), y.get(k)) for k in sorted(set(x) | set(y))]
    elif old.name == "tables.md":
        x, y = dict(cells(a.decode())), dict(cells(b.decode()))
        values += [(old.name, k, x.get(k), y.get(k)) for k in sorted(set(x) | set(y))]

J = {p.stem: json.loads(p.read_text()) for p in NEW.glob("*.json")}
cnt = J["count"]
sc = {n: J[f"score_{n}"] for n in NAMES}
gt = {n: J[f"gate_{n}"] for n in NAMES}
bs = {n: J[f"beside_{n}"] for n in NAMES}
z, i = sc["ZL3b"], sc["IT2a"]

flat = lambda s: " ".join(s.split())  # noqa: E731
texts = {"README.md": flat((OLD / "README.md").read_text()), "plan.md": flat((OLD / "plan.md").read_text())}
with open(ROOT / "findings.csv", newline="") as f:
    texts["F870"] = flat(" ".join(next(r for r in csv.reader(f) if r and r[0] == "F870")))

quoted = []


def q(src, phrase):
    quoted.append((src, phrase, phrase in texts[src]))


def s2(x):
    return f"{x:+.2f}"


def p2(x):
    return f"{x:+.2f}".replace("0.", ".", 1) if abs(x) < 1 else f"{x:+.2f}"


def p3(x):
    return f"{x:+.3f}".replace("0.", ".", 1)


def iv(r, fmt=lambda v: f"{v:+.3f}"):
    return f"{fmt(r['lo'])} to {fmt(r['hi'])}"


R = "README.md"
q(R, f"(ZL3b D {z['AB']['d']:+.3f}, IT2a D {i['AB']['d']:+.3f}, intervals above 0, both gates passed {gt['ZL3b']['prefix']['calls']['prefix']} of 20)")
q(R, f"(D {bs['ZL3b']['linestart_same_pages']['d']:+.1f} and {bs['IT2a']['linestart_same_pages']['d']:+.1f})")
q(R, f"A alone is {s2(z['A']['d'])} and {s2(i['A']['d'])}")
q(R, f"ZL3b {gt['ZL3b']['prefix']['calls']['prefix']}, IT2a {gt['IT2a']['prefix']['calls']['prefix']} |")
q(R, f"ZL3b {gt['ZL3b']['lex']['calls']['lexical']} ({gt['ZL3b']['lex']['calls']['prefix']} prefix), IT2a {gt['IT2a']['lex']['calls']['lexical']} ({gt['IT2a']['lex']['calls']['prefix']})")
for n in NAMES:
    a = sc[n]["AB"]
    call = {"prefix": "start", "lexical": "margin"}.get(sc[n]["call"], sc[n]["call"])
    q(R, f"| {n} | {a['units']} ({a['ls_included']}) | {a['d']:+.3f} | {iv(a)} | {call} |")
    for lab, r in (("restart, A only", sc[n]["A"]), ("restart, B only", sc[n]["B"]), ("last word before a gap", bs[n]["before"]),
                   ("line starts on the same pages (T776 rule)", bs[n]["linestart_same_pages"])):
        u, inc = (r["units"], r["ls_included"])
        q(R, f"| {n} | {lab} | {u} ({inc}) | {r['d']:+.3f} | {iv(r)} |")
q(R, f"prefix plant {s2(gt['ZL3b']['prefix']['mean_d'])} and {s2(gt['IT2a']['prefix']['mean_d'])}; lexical plant "
     f"{s2(gt['ZL3b']['lex']['mean_d'])} and {s2(gt['IT2a']['lex']['mean_d'])}")
q(R, f"Pooled D ({s2(z['AB']['d'])}) is larger than A alone ({s2(z['A']['d'])}) and B alone ({s2(z['B']['d'])} and {s2(i['B']['d'])})")
ca, call_ = cnt["ZL3b"]["A"], cnt["ZL3b"]["AB"]
q(R, f"Restarts are {100 * ca['ls'] / call_['ls']:.0f}% A ({ca['ls']} of {call_['ls']} in ZL3b) while the mid-line pool is "
     f"{100 * ca['mid'] / call_['mid']:.0f}% A ({ca['mid']:,} of {call_['mid']:,})")
q(R, f"a smaller lift ({s2(bs['ZL3b']['before']['d'])} and {s2(bs['IT2a']['before']['d'])}")
q(R, f"{z['AB']['d01']:+.3f} (ZL3b) and {i['AB']['d01']:+.3f} (IT2a)")
q(R, f"`ch` {s2(z['AB']['splits']['ch']['d'])} and {s2(i['AB']['splits']['ch']['d'])}, `sh` "
     f"{s2(z['AB']['splits']['sh']['d'])} and {s2(i['AB']['splits']['sh']['d'])}")
bparts = [v for s in (z, i) for v in s["B"]["splits"].values()]
q(R, f"B alone has {min(v['units'] for v in bparts)} to {max(v['units'] for v in bparts)} units in each part")

P = "plan.md"
b = {n: cnt[n]["beside"] for n in NAMES}
q(P, f"Restart units: ZL3b {cnt['ZL3b']['AB']['ls']} ({cnt['ZL3b']['AB']['ls_included']} in included strata), "
     f"IT2a {cnt['IT2a']['AB']['ls']} ({cnt['IT2a']['AB']['ls_included']})")
q(P, f"before a gap ZL3b {b['ZL3b']['before']['ls']} ({b['ZL3b']['before']['ls_included']}), IT2a {b['IT2a']['before']['ls']} ({b['IT2a']['before']['ls_included']})")
q(P, f"ZL3b {b['ZL3b']['linestart_same_pages']['ls']} ({b['ZL3b']['linestart_same_pages']['ls_included']}), "
     f"IT2a {b['IT2a']['linestart_same_pages']['ls']} ({b['IT2a']['linestart_same_pages']['ls_included']})")
t776 = json.loads((ROOT / "results/t776/count.json").read_text())
q(P, f"T776 had {t776['ZL3b']['AB']['ls']} and {t776['IT2a']['AB']['ls']} line-start units")
for n in NAMES:
    for sec in ("AB", "A", "B"):
        r = cnt[n][sec]
        q(P, f"| {n} | {sec} | {r['ls']} | {r['mid']} | {r['pages']} | {r['included']} | {r['ls_included']} |")
    n1, n0 = cnt[n]["AB"]["n1"], cnt[n]["AB"]["n0"]
    block = texts[P].split(f"**{n}**")[1].split("**IT2a**")[0]
    for pi, pre in enumerate(("ch", "sh")):
        for ln in range(5):
            ks = [(pi * 5 + ln) * 5 + f for f in range(5)]
            row = f"| {pre} | {ln + 2 if ln < 4 else '6+'} | " + " | ".join(f"{n1[k]} / {n0[k]}" for k in ks) + " |"
            quoted.append((P, f"{n} {row}", row in block))

F = "F870"
a = z["A"]
q(F, f"(D {p3(z['AB']['d'])}, {iv(z['AB'], p3)} in ZL over {z['AB']['units']} units; IT2a {p3(i['AB']['d'])})")
q(F, f"both gates passed {gt['ZL3b']['prefix']['calls']['prefix']} of 20")
q(F, f"(ZL {p2(a['d'])}, {iv(a, p2)}; IT2a {p2(i['A']['d'])}, {iv(i['A'], p2)})")
q(F, f"restarts are {100 * ca['ls'] / call_['ls']:.0f}% A against a {100 * ca['mid'] / call_['mid']:.0f}% A pool")
q(F, f"B holds 0 on {z['B']['units']} and {i['B']['units']} units")
q(F, f"the last word before a gap {p2(bs['ZL3b']['before']['d'])} ({iv(bs['ZL3b']['before'], p2)})")
q(F, f"same-page line starts {p2(bs['ZL3b']['linestart_same_pages']['d'])} and {p2(bs['IT2a']['linestart_same_pages']['d'])}")

claims = [
    ("B holds 0 in both readings", all(s["B"]["lo"] <= 0 <= s["B"]["hi"] for s in (z, i))),
    ("A alone stays above 0 in both readings", all(s["A"]["lo"] > 0 for s in (z, i))),
    ("old 0/1 intervals above 0", all(s["AB"]["lo01"] > 0 for s in (z, i))),
    ("f(chR) 20+ and under 20 above 0 in A+B, both readings",
     all(s["AB"]["splits"][k]["lo"] > 0 for s in (z, i) for k in ("f(chR) 20+", "f(chR) under 20"))),
    ("every B part holds 0", all(v["lo"] <= 0 <= v["hi"] for v in bparts)),
    ("IT2a before-gap interval touches 0, ZL above 0", bs["IT2a"]["before"]["lo"] <= 0 < bs["ZL3b"]["before"]["lo"]),
    ("observed D about a third of the prefix plant", all(.28 < sc[n]["AB"]["d"] / gt[n]["prefix"]["mean_d"] < .39 for n in NAMES)),
]

buf = io.StringIO()
w = csv.writer(buf, lineterminator="\n")
w.writerow(["file", "key", "t778", "replay", "equal"])
w.writerows((f, k, x, y, x == y) for f, k, x, y in values)
(OUT / "compare.csv.gz").write_bytes(gzip.compress(buf.getvalue().encode(), mtime=0))
(OUT / "files.csv").write_text("file,result\n" + "".join(f"{f},{r}\n" for f, r in files))
md = ["# Numbers quoted in T778's README, plan and F870, rebuilt from the replay", "",
      "| Source | Rebuilt phrase or row | Found in old text |", "|---|---|:---:|"]
md += [f"| {s} | {p.replace('|', '¦')} | {'yes' if ok else 'NO'} |" for s, p, ok in quoted]
md += ["", "# Prose claims", "", "| Claim | Holds on the replay |", "|---|:---:|"]
md += [f"| {c} | {'yes' if ok else 'NO'} |" for c, ok in claims]
(OUT / "quoted.md").write_text("\n".join(md) + "\n")

per = {}
for f, k, x, y in values:
    n, bad = per.get(f, (0, 0))
    per[f] = (n + 1, bad + (x != y))
for f, (n, bad) in per.items():
    print(f"{f}: {n} values, {bad} differ")
for r in sorted({r for _, r in files}):
    print(f"{r}: {sum(x == r for _, x in files)} files")
print(f"quoted: {sum(ok for *_, ok in quoted)} of {len(quoted)} found; claims: {sum(ok for _, ok in claims)} of {len(claims)}")
for s, p, ok in quoted:
    if not ok:
        print("NOT FOUND", s, p)
for c, ok in claims:
    if not ok:
        print("FAILS", c)


def load(root, stem):
    return json.loads((root / f"{stem}.json").read_text())


def num(root, n, which):
    s = load(root, f"score_{n}")
    r = s[which] if which in ("AB", "A", "B") else load(root, f"beside_{n}")[which]
    return f"{r['units']} ({r['ls_included']}) · {r['d']:+.6f} · {r['lo']:+.6f} to {r['hi']:+.6f}"


def gate(root, n, which):
    g = load(root, f"gate_{n}")[which]
    c = g["calls"]
    return f"{c['prefix']} / {c['lexical']} / {c['below']} · mean D {g['mean_d']:+.6f}"


rows = []
for n in NAMES:
    for lab, k in (("restart A+B", "AB"), ("restart A", "A"), ("restart B", "B"), ("before a gap", "before"), ("line start, same pages", "linestart_same_pages")):
        rows.append((f"{n} {lab}: units (included) · D · 95% interval", num(OLD, n, k), num(NEW, n, k)))
    for lab, k in (("prefix plant", "prefix"), ("lexical plant", "lex")):
        rows.append((f"{n} gate, {lab}: called prefix / lexical / below", gate(OLD, n, k), gate(NEW, n, k)))
    rows.append((f"{n} call", load(OLD, f"score_{n}")["call"], load(NEW, f"score_{n}")["call"]))

steps = [line.split() for line in (OUT / "run.log").read_text().splitlines()]
differ = sum(x != y for *_, x, y in values) + sum(r in ("DIFFERS", "missing") for _, r in files)
verdict = "supported" if not differ and all(x == y for _, x, y in rows) else "refuted"
count = lambda r: sum(x == r for _, x in files)  # noqa: E731

readme = f"""# T1183: does T778 reproduce on a replay of its own scripts? (issue #786)

## Verdict: {verdict}

T778's committed scripts, run unchanged on the current data, give the same numbers. All {len(values):,} JSON values and `tables.md` cells
are equal, and `t778.svg` is byte-identical. F870's values reproduce, but its text misrounds one bound (below).

## Files (results/t778 against results/t1183/replay, `plan.md` and `README.md` left out)

| Result | Files |
|---|---:|
| byte-identical | {count('byte-identical')} |
| done files, same but clock time | {count('same but clock time')} |
| mutation logs, same but traceback path and line | {count('same but traceback path and line')} |
| differs or missing | {count('DIFFERS') + count('missing')} |

The traceback line numbers moved because T778's mutation logs came from the script at c6b074e3. Its later edit (77cdee4a)
touched `run_report` only. All eight error messages match. The replay also keeps done files for count, report and fixtures,
which T778 did not commit. No replayed file is over 100 kB, so there is no `texts.sha256`.

## Scored numbers

| Item | T778 | Replay |
|---|---|---|
"""
readme += "".join(f"| {a} | {b} | {c} |\n" for a, b, c in rows)
readme += f"""
## Every other compared number

| File | Holds |
|---|---|
| `compare.csv.gz` | all {len(values):,} JSON values and `tables.md` cells, T778 against replay |
| `files.csv` | the result for each file |
| `quoted.md` | {len(quoted)} phrases and rows from T778's README, plan and F870, rebuilt from the replay ({sum(ok for *_, ok in quoted)} found), and {len(claims)} prose claims ({sum(ok for _, ok in claims)} hold) |

## One wording slip in F870

F870 gives the IT2a A-only interval as "+.19 to +.68". The lower bound is 0.184981 in `results/t778/score_IT2a.json` and in the
replay, which rounds to +.18. T778's `tables.md:61` prints +0.185, so it was rounded twice. The bound stays above 0 and no call
changes. `findings.csv` (line 871) is not edited.

Also: the count table's last column in `tables.md` is headed "Line-start units in included strata" but holds restart units.

## Process claims in F870

`git log` shows plan and counts at c6b074e3 (06:18:39), gates at 45200b9d (06:19:47) and scores first committed at 77cdee4a
(06:21:43). `plan.md` changed only two table headings after c6b074e3.

## Commands and exit codes

`scripts/t1183_run.sh`, then `python3.14 -I -B scripts/t1183_compare.py` (exit 0). Full commands are in `plan.md`.
The mutations are meant to exit 1.

| Step | Exit | Seconds |
|---|---:|---:|
"""
readme += "".join(f"| {s[0]} | {s[2]} | {s[3]} |\n" for s in steps)
(OUT / "README.md").write_text(readme)
print(verdict)
