"""Compare the T119 recount with the logged values. Usage: t1498_compare.py REPO OUTDIR"""
import csv, json, math, sys

LANGS = ["Latin", "Italian", "German", "Finnish", "Vietnamese"]
REPORT = "results/t117_122.md"
DECIDING = ("verses", "last", "kept", "cut")
DRAWN = ("kept", "cut")
FORMAT = {"verses": "{:.0f}", "first": "{:.1f}", "last": "{:.1f}", "kept": "{:.0f}", "cut": "{:.0f}"}


def logged_table(repo):
    rows, inside = {}, False
    with open(f"{repo}/{REPORT}", encoding="utf-8") as fh:
        for number, line in enumerate(fh, 1):
            if line.startswith("## "):
                inside = line.startswith("## T119")
            cells = [c.strip().rstrip("%").replace(",", "") for c in line.split("|")[1:-1]]
            if inside and cells and cells[0] in LANGS:
                rows[cells[0]] = (number, dict(zip(FORMAT, map(float, cells[1:]))))
    assert list(rows) == LANGS, rows
    return rows


def ledger_line(repo, path, ident):
    with open(f"{repo}/{path}", encoding="utf-8") as fh:
        for number, line in enumerate(fh, 1):
            if line.startswith(ident + ","):
                return f"{path}:{number}", line
    raise SystemExit(f"{ident} not found in {path}")


def tolerance(column, sd):
    return 4 * math.sqrt(2) * sd + 0.5 if column in DRAWN else 0.0


def match(column, target, own, sd):
    if FORMAT[column].format(own) == FORMAT[column].format(target):
        return True
    return column in DRAWN and abs(target - own) <= tolerance(column, sd)


def passes(values):
    return values["kept"] <= 50 and values["last"] >= 1.0


def call(rows):
    if sum(passes(v) for v in rows.values()) >= 4:
        return "supported"
    if sum(v["kept"] >= 80 for v in rows.values()) >= 4:
        return "refuted"
    return "undecided"


def write(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        out = csv.writer(fh, lineterminator="\n")
        out.writerow(header)
        out.writerows(rows)


def main(repo, outdir):
    data = json.load(open(f"{outdir}/recount.json", encoding="utf-8"))
    logged = logged_table(repo)
    checks = []
    for lang in LANGS:
        number, target = logged[lang]
        own = data["judged"][lang]
        for column in FORMAT:
            s = data["spread"][lang].get(column, {"sd": 0.0, "mean": own[column], "n": 1})
            mean_bar = (4 * s["sd"] * math.sqrt(1 + 1 / s["n"]) + 0.5) if column in DRAWN else 0.0
            mean_ok = (abs(target[column] - s["mean"]) <= mean_bar) if column in DRAWN else ""
            checks.append([f"{lang} {column}", f"{REPORT}:{number}", FORMAT[column].format(target[column]),
                           f"{own[column]:.4f}", f"{tolerance(column, s['sd']):.2f}",
                           f"{s['mean']:.2f}" if column in DRAWN else "",
                           f"{s['sd']:.2f}" if column in DRAWN else "",
                           mean_ok if mean_ok == "" else ("match" if mean_ok else "FAIL"),
                           "yes" if column in DECIDING else "no",
                           "match" if match(column, target[column], own[column], s["sd"]) else "FAIL"])

    judged = data["judged"]
    where, _ = ledger_line(repo, "findings.csv", "F116")
    both = [x for x in LANGS if passes(judged[x])]
    # the bars applied to values rounded as the report prints them
    rounded = {x: {c: float(FORMAT[c].format(judged[x][c])) for c in ("kept", "last")} for x in LANGS}
    both_rounded = [x for x in LANGS if passes(rounded[x])]
    kepts = sorted(float(FORMAT["kept"].format(judged[x]["kept"])) for x in LANGS)
    lasts = [float(FORMAT["last"].format(judged[x]["last"])) for x in LANGS]
    cutv = [float(FORMAT["cut"].format(judged[x]["cut"])) for x in LANGS]
    for name, target, own in (
            ("pass both, printed digits", "Latin+Finnish", "+".join(both_rounded)),
            ("pass both, unrounded", "Latin+Finnish", "+".join(both)),
            ("call, printed digits", "undecided", call(rounded)),
            ("call, unrounded", "undecided", call(judged)),
            ("kept range of 4 lowest", "32-45", f"{kepts[0]:.0f}-{kepts[3]:.0f}"),
            ("last info range", "0.6-1.1", f"{min(lasts):.1f}-{max(lasts):.1f}"),
            ("cut kept range", "72-135", f"{min(cutv):.0f}-{max(cutv):.0f}")):
        deciding = "no" if name == "pass both, unrounded" else "yes"
        checks.append([name, where, target, own, "0", "", "", "", deciding,
                       "match" if target == own else "FAIL"])

    write(f"{outdir}/checks.csv",
          ["check", "file_line", "logged", "own", "tolerance", "seed_mean", "seed_sd",
           "seed_mean_verdict", "deciding", "verdict"], checks)

    write(f"{outdir}/spread.csv", ["language", "text", "seeds", "mean", "sd", "p2.5", "p97.5",
                                   "seeds_le50", "seeds_ge80"],
          [[x, t, s["n"], f"{s['mean']:.2f}", f"{s['sd']:.2f}", f"{s['lo']:.1f}", f"{s['hi']:.1f}",
            s["le50"], s["ge80"]] for x in LANGS for t, s in data["spread"][x].items()])

    toggles = []
    for name in sorted({n for x in LANGS for n in data["toggles"][x]}):
        for lang in LANGS:
            if name not in data["toggles"][lang]:
                continue
            v = data["toggles"][lang][name]
            target = logged[lang][1]
            off = [c for c in FORMAT if FORMAT[c].format(v[c]) != FORMAT[c].format(target[c])]
            toggles.append([name, lang] + [f"{v[c]:.2f}" for c in FORMAT] + [" ".join(off)])
    write(f"{outdir}/unstated.csv", ["toggle", "language", *FORMAT, "differs_from_logged"], toggles)

    # negative control: each language's recount against the next language's logged row
    wrong = sum(not match(c, logged[LANGS[(i + 1) % 5]][1][c], judged[x][c],
                          data["spread"][x].get(c, {"sd": 0.0})["sd"])
                for i, x in enumerate(LANGS) for c in FORMAT)
    failed = [r for r in checks if r[-1] == "FAIL"]
    print(f"checks {len(checks)}, failed {len(failed)}, deciding failed "
          f"{sum(r[-2] == 'yes' for r in failed)}; control (rows rotated) fails {wrong} of 25")
    for r in failed:
        print("FAIL", r)
    assert wrong > 0, "control did not fail"


if __name__ == "__main__":
    main(*sys.argv[1:3])
