"""T1598: check reproduction and the deciding rows, and write results/t1598/rows.csv and calls.csv."""
import csv, json, math, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results/t1598"
SEEDS = range(5)
ROWS, CALLS, FAILS = [], [], []


def logs(name, loader, ranks, k):
    text = (RES / f"logs/{name}.{loader}.{ranks}.s{k}.out").read_text()
    return {l.split("\t")[1]: [float(x) for x in l.split("\t")[2:]] for l in text.splitlines() if l.startswith("full\t")}


def sheet(name, ranks, k, ext):
    return json.loads((RES / f"out/{name}.committed.{ranks}.s{k}.{ext}").read_text())


def span(values, digits=3):
    lo, hi = (f"{f(values):+.{digits}f}" for f in (min, max))
    return lo if lo == hi else f"{lo}..{hi}"


def spread(cases, digits=3):
    """cases: one list of rhos per hash seed, each list in r-seed order."""
    return " ".join(span(v, digits) for v in zip(*cases))


def rho_ok(logged, values, digits, what):
    half = .5 * 10 ** -digits
    if not min(values) - half <= logged <= max(values) + half:
        FAILS.append(f"{what}: logged {logged} outside {min(values)}..{max(values)}")


def p_ok(logged, own, what, n=200):
    hits = [round(p * (n + 1)) - 1 for p in (logged, own)]
    if any(h in (0, n) for h in hits):
        q = (sum(hits) + 1) / (2 * n + 2); se = [math.sqrt(q * (1 - q) / n)] * 2
    else:
        se = [math.sqrt(h / n * (1 - h / n) / n) for h in hits]
    if abs(logged - own) > 4 * math.hypot(*se) + .0005:
        FAILS.append(f"{what}: p logged {logged}, own {own}")


def held(flags):
    return "holds" if all(flags) else "fails" if not any(flags) else f"holds in {sum(flags)} of {len(flags)} seeds"


def call(finding, row, orig, avg):
    a, b = held(orig), held(avg)
    CALLS.append(dict(finding=finding, deciding_row=row, original=a, average=b, crosses="yes" if a != b else "no"))
    return a, b


def row(finding, script, quantity, logged, reproduced, average, bar="", logged_call="", average_call=""):
    crosses = "" if not logged_call else "yes" if logged_call != average_call else "no"
    ROWS.append(dict(finding=finding, script=script, quantity=quantity, logged=logged, reproduced=reproduced,
                     average_rank=average, bar=bar, call_as_logged=logged_call, call_average_ranks=average_call,
                     crosses=crosses))


def f062():
    s = "t066_stream.py"
    md = (ROOT / "results/t066.md").read_text()
    logged = {m[1]: (int(m[2]), float(m[3])) for m in re.finditer(r"^\| ([A-Z][^|]*?) \| (\d+) \| ([-+][\d.]+) \|$", md, re.M)}
    assert len(logged) == 8
    for loader, finding in (("logged", "F062"), ("committed", "F062 (committed loader)")):
        runs = {ranks: [logs("t066_stream", loader, ranks, k) for k in SEEDS] for ranks in ("original", "average")}
        printed = (RES / f"logs/t066_stream.{loader}.original.s0.out").read_text()
        cells = {m[1]: int(m[2]) for m in re.finditer(r"^\| ([A-Z][^|]*?) \| (\d+) \| [-+][\d.]+ \|$", printed, re.M)}
        langs = [t for t in logged if t not in ("Voynich A", "Voynich B", "Timm generator")]
        for t, (n, rho) in logged.items():
            orig, avg = ([r[t][0] for r in runs[k]] for k in ("original", "average"))
            if loader == "logged":
                rho_ok(rho, orig, 2, f"F062 {t}")
                if cells[t] != n: FAILS.append(f"F062 {t}: cells {cells[t]}, logged {n}")
            row(finding, s, f"rho {t} ({cells[t]} cells; logged {n})", f"{rho:+.2f}", span(orig), span(avg))
        for L in "AB":
            flags = {k: [r[f"Voynich {L}"][0] >= max(r[t][0] for t in langs) + .2 for r in v] for k, v in runs.items()}
            if loader == "logged":
                a, b = call(finding, f"Voynich {L} rho >= largest language + .2", flags["original"], flags["average"])
            else:
                a, b = held(flags["original"]), held(flags["average"])
            gap = {k: span([r[f"Voynich {L}"][0] - max(r[t][0] for t in langs) for r in v]) for k, v in runs.items()}
            row(finding, s, f"Voynich {L} minus largest language",
                f"{logged[f'Voynich {L}'][1] - max(logged[t][1] for t in langs):+.2f}",
                gap["original"], gap["average"], ">= .2", a, b)


def f185():
    s = "t177_183.py"
    md = (ROOT / "results/t177_183.md").read_text()
    block = md[md.index("## T183"):]
    logged = {m[1]: (int(m[2]), float(m[3]), float(m[4]))
              for m in re.finditer(r"^\| ((?:Latin|Naibbe|Voynich)[^|]*?) \| (\d+) \| ([-+][\d.]+) \| ([\d.]+) \|$", block, re.M)}
    assert len(logged) == 3
    runs = {ranks: [logs("t177_183", "committed", ranks, k) for k in SEEDS] for ranks in ("original", "average")}
    for t, (pages, rho, p) in logged.items():
        flag = (lambda r: r[t][1] >= .05) if t.startswith("Naibbe") else (lambda r: r[t][0] > .1 and r[t][1] < .01)
        bar = "p >= .05" if t.startswith("Naibbe") else "rho > .1 and p < .01"
        orig, avg = ([r[t] for r in runs[k]] for k in ("original", "average"))
        rho_ok(rho, [x[0] for x in orig], 3, f"F185 {t}")
        for x in orig: p_ok(p, x[1], f"F185 {t}")
        printed = (RES / "logs/t177_183.committed.original.s0.out").read_text()
        if f"| {t} | {pages} |" not in printed: FAILS.append(f"F185 {t}: page count")
        a, b = call("F185", f"{t}: {bar}", *([flag(r) for r in runs[k]] for k in ("original", "average")))
        row("F185", s, f"rho {t} ({pages} pages)", f"{rho:+.3f}", span([x[0] for x in orig]), span([x[0] for x in avg]),
            bar, a, b)
        row("F185", s, f"p {t}", f"{p:.3f}", " ".join(sorted({f'{x[1]:.3f}' for x in orig})),
            " ".join(sorted({f'{x[1]:.3f}' for x in avg})))


def f559():
    s = "t487_sweep.py"
    old = json.loads((ROOT / "results/t487/sweep.json").read_text())
    runs = {ranks: [sheet("t487_sweep", ranks, k, "sweep.json") for k in SEEDS] for ranks in ("original", "average")}
    for L in "AB":
        orig, avg = ([r["voynich"][L] for r in runs[k]] for k in ("original", "average"))
        rho_ok(old["voynich"][L][0], [x[0] for x in orig], 3, f"F559 Voynich {L}")
        for x in orig: p_ok(old["voynich"][L][1], x[1], f"F559 Voynich {L}")
        row("F559", s, f"Voynich {L} rho; p", f"{old['voynich'][L][0]:+.3f}; {old['voynich'][L][1]:.3f}",
            f"{span([x[0] for x in orig])}; {orig[0][1]:.3f}", f"{span([x[0] for x in avg])}; {avg[0][1]:.3f}")

    def matched(v): return sum(a >= .1 and p < .01 for a, p in v)

    for r, values in old["sweep"].items():
        for i, (a, p) in enumerate(values):
            own = [run["sweep"][r][i] for run in runs["original"]]
            rho_ok(round(a, 3), [x[0] for x in own], 3, f"F559 r {r} seed {455 + i}")
            for x in own: p_ok(p, x[1], f"F559 r {r} seed {455 + i}")
        orig, avg = ([run["sweep"][r] for run in runs[k]] for k in ("original", "average"))
        counts = {k: sorted({matched(v) for v in x}) for k, x in (("o", orig), ("a", avg))}
        for v in orig:
            if matched(v) != matched(values): FAILS.append(f"F559 r {r}: matched {matched(v)}, logged {matched(values)}")
        row("F559", s, f"r {r} rho, seeds 455-459", " ".join(f"{a:+.3f}" for a, _ in values),
            spread([[a for a, _ in v] for v in orig]), spread([[a for a, _ in v] for v in avg]))
        row("F559", s, f"r {r} seeds with rho >= .1 and p < .01", matched(values),
            " ".join(map(str, counts["o"])), " ".join(map(str, counts["a"])), "" if r == "0" else "< 3",
            *(() if r == "0" else (held([matched(v) < 3 for v in orig]), held([matched(v) < 3 for v in avg]))))

    def control(run):
        top = max(a for a, _ in run["sweep"]["0"])
        return all(a > top and p < .01 for a, p in run["sweep"]["1.0"])

    a, b = call("F559", "control 4: every r = 1 rho above every r = 0 rho, p < .01",
                *([control(x) for x in runs[k]] for k in ("original", "average")))
    row("F559", s, "control 4 passes", "fails", a, b, "logged fail", a, b)
    call("F559", "no r has 3 of 5 seeds matching",
         *([all(matched(v) < 3 for r, v in x["sweep"].items() if r != "0") for x in runs[k]]
           for k in ("original", "average")))


def f566():
    s = "t498_sheet_mutate.py"
    old = json.loads((ROOT / "results/t498/t498.json").read_text())
    new = {k: sheet("t498_sheet_mutate", k, 0, "json") for k in ("original", "average")}
    if new["original"] != old: FAILS.append("F566: original-rank JSON differs from the logged one")
    md = {k: (RES / f"out/t498_sheet_mutate.committed.{k}.s0.md").read_text() for k in new}
    three = lambda old_v, o, a, f: (f(old_v), f(o), f(a))
    pick = (old, new["original"], new["average"])

    def show(quantity, f, bar="", flag=None):
        values = [f(x) for x in pick]
        calls = ()
        if flag:
            calls = call("F566", f"{quantity}: {bar}", [flag(pick[1])], [flag(pick[2])])
        row("F566", s, quantity, *values, bar, *calls)

    signed = lambda v: " ".join(f"{x:+.3f}" for x in v)
    for L in "AB":
        show(f"Voynich {L} rho; p", lambda x: f"{x['voynich'][L]['drift'][0]:+.3f}; {x['voynich'][L]['drift'][1]:.3f}")
    for n in "1234":
        passed = {k: bool(re.search(rf"^{n}\. .*: pass$", t, re.M)) for k, t in md.items()}
        a, b = call("F566", f"control {n} passes", [passed["original"]], [passed["average"]])
        row("F566", s, f"control {n}", "pass", a, b, "pass", a, b)
    for r in old["control"]:
        show(f"progressive control r {r} rho", lambda x: signed(x["control"][r]["rho"]))
        show(f"progressive control r {r} seeds with rho > .15", lambda x: sum(v > .15 for v in x["control"][r]["rho"]))
    for L in "AB":
        show(f"r 0 {L} rho", lambda x: signed(x["off"][L]["rho"]))
        show(f"r 0 {L} seeds matching drift", lambda x: x["off"][L]["matched"])
    for r in old["grid"]:
        show(f"grid A r {r} rho", lambda x: signed(x["grid"][r]["rho"]))
        show(f"grid A r {r} seeds matching drift", lambda x: x["grid"][r]["matched"], ">= 3 of 5",
             lambda x: x["grid"][r]["matched"] >= 3)
        show(f"grid A r {r} median misses", lambda x: x["grid"][r]["median"])
    a, b = call("F566", "chosen r = .1", [new["original"]["chosen"] == .1], [new["average"]["chosen"] == .1])
    row("F566", s, "chosen r", *(x["chosen"] for x in pick), "least median misses among matching r", a, b)
    show("held-out B rho", lambda x: signed(x["heldout"]["rho"]))
    show("held-out B seeds matching drift", lambda x: x["heldout"]["matched"], ">= 3 of 5",
         lambda x: x["heldout"]["matched"] >= 3)
    show("held-out B median misses", lambda x: x["heldout"]["median"], "<= 4", lambda x: x["heldout"]["median"] <= 4)
    show("chosen r on A median misses", lambda x: x["grid"][str(x["chosen"])]["median"], "<= 3",
         lambda x: x["grid"][str(x["chosen"])]["median"] <= 3)
    a, b = call("F566", "verdict is undecided",
                [new["original"]["verdict"] == "undecided"], [new["average"]["verdict"] == "undecided"])
    row("F566", s, "verdict", *(x["verdict"] for x in pick), "", old["verdict"], new["average"]["verdict"])


def write(name, rows):
    with open(RES / name, "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)


f062(); f185(); f559(); f566()
missed = {f.split()[0] for f in FAILS}
for x in ROWS + CALLS:
    x["judged"] = "no (outside planned tolerance)" if x["finding"].split()[0] in missed else "yes"
write("rows.csv", ROWS); write("calls.csv", CALLS)
print(f"reproduction failures: {len(FAILS)}")
for x in FAILS: print("  " + x)
judged = [c for c in CALLS if c["judged"] == "yes"]
print(f"deciding rows: {len(CALLS)}; crossing: {sum(c['crosses'] == 'yes' for c in CALLS)}")
print(f"judged: {len(judged)}; crossing: {sum(c['crosses'] == 'yes' for c in judged)}")
for c in CALLS:
    print(f"{c['finding']} | {c['deciding_row']} | {c['original']} | {c['average']} | {c['crosses']}")
