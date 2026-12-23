"""T1222: compare the recount (t1222_recount.py output) with the numbers printed in T576's t576.md, plan.md and findings row F655.
Usage: t1222_compare.py WT RUNDIR OUTDIR   (WT = worktree root, RUNDIR = t1222_recount output)"""
import csv, json, re, statistics, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1222_recount as R  # noqa: E402

NL = chr(10)


def fmt(x, d=3):
    s = f"{x:+.{d}f}"
    return s


def lead(s):
    return s.replace("+0.", "+.").replace("-0.", "-.")


def main(wt, rundir, outdir):
    R.priority()
    wt, rundir, outdir = Path(wt), Path(rundir), Path(outdir)
    md = (wt / "results/t576/t576.md").read_text(encoding="utf-8").split(NL)
    plan = (wt / "results/t576/plan.md").read_text(encoding="utf-8").split(NL)
    summ = json.loads((rundir / "summary.json").read_text())
    rows = list(csv.DictReader(open(rundir / "edge.csv", encoding="utf-8")))
    ex = {(r["arm"], r["layout"], int(r["seed"])): float(r["excess"]) for r in rows}
    med = {tuple(k.split("|")): v for k, v in summ["median"].items()}
    checks = []

    def add(cid, what, reviewed, mine, ok, where, case=""):
        checks.append(dict(id=cid, quantity=what, reviewed=reviewed, recount=mine, match="yes" if ok else "NO", reviewed_at=where, case=case))

    mdp = "results/t576/t576.md"
    # 1. per-seed edge excess, t576.md "Edge excess per seed"
    names = {"r to " + t: "r_" + t for t in R.TABLES}; names["r to beta1 (r2)"] = "r_beta1"; names["no y entry"] = "noy"
    start = next(i for i, l in enumerate(md) if l.startswith("### Edge excess per seed"))
    for i in range(start, start + 12):
        m = re.match(r"\| (.+?) \| (.+?) \| (.+?) \|$", md[i])
        if not m or m.group(1) not in names: continue
        arm = names[m.group(1)]
        for L, col in (("B", m.group(2)), ("A", m.group(3))):
            vals = col.split(", ")
            for s, v in zip(R.SEEDS, vals):
                mine = fmt(ex[arm, L, s])
                add(f"seed_{arm}_{L}_{s}", f"edge excess {arm} {L} seed {s}", v, mine, mine == v, f"{mdp}:{i + 1}",
                    "" if mine == v else f"{arm}_{L}_seed{s}.lines.jsonl (branch 66bb3c7) recount {ex[arm, L, s]!r}")
    # 2. medians, t576.md "Medians" table
    start = next(i for i, l in enumerate(md) if l.startswith("### Medians"))
    lab = {f"{L}, r to {t}": ("r_" + t, L) for L in "BA" for t in R.TABLES}
    for L in "BA": lab[f"{L}, r to beta1 (r2)"] = ("r_beta1", L); lab[f"{L}, no y entry"] = ("noy", L)
    for i in range(start, start + 20):
        m = re.match(r"\| ([AB], .+?) \| ([+-]\d\.\d{3}) \|", md[i])
        if not m or m.group(1) not in lab: continue
        a, L = lab[m.group(1)]; mine = fmt(med[a, L])
        add(f"median_{a}_{L}", f"median edge excess {a} {L}", m.group(2), mine, mine == m.group(2), f"{mdp}:{i + 1}",
            "" if mine == m.group(2) else f"median of five {a}_{L}_seed860-864, recount {med[a, L]!r}")
    # 3. concentration and q share, t576.md first table, plan.md 6-decimal table
    start = next(i for i, l in enumerate(md) if l.startswith("### B and A edge excess by the table named"))
    for i in range(start, start + 10):
        m = re.match(r"\| (alpha|beta1|beta2|beta3|gamma1|gamma2) \| (\d\.\d{4}) \| (\d+\.\d)% \| ([+-]\d\.\d{3}) \| ([+-]\d\.\d{3}) \|", md[i])
        if not m: continue
        t = m.group(1); c = f"{summ['conc'][t]:.4f}"; q = f"{summ['qshare'][t] * 100:.1f}"
        add(f"conc4_{t}", f"concentration {t}", m.group(2), c, c == m.group(2), f"{mdp}:{i + 1}")
        add(f"qshare_{t}", f"q share {t} (%)", m.group(3), q, q == m.group(3), f"{mdp}:{i + 1}")
        for L, v in (("B", m.group(4)), ("A", m.group(5))):
            mine = fmt(med["r_" + t, L])
            add(f"table_{t}_{L}", f"edge excess r to {t} {L} (first table)", v, mine, mine == v, f"{mdp}:{i + 1}")
    pp = "results/t576/plan.md"
    for i, l in enumerate(plan):
        m = re.match(r"\| (alpha|beta1|beta2|beta3|gamma1|gamma2) \| \d+ \| .+? \| (\d+) \| (\d\.\d{6}) \| (\d+) of 46", l)
        if not m: continue
        t = m.group(1); c = f"{summ['conc'][t]:.6f}"
        add(f"conc6_{t}", f"concentration {t} (6 decimals)", m.group(3), c, c == m.group(3), f"{pp}:{i + 1}")
        add(f"qcount_{t}", f"q count {t} of 46", m.group(4), str(round(summ["qshare"][t] * 46)), int(m.group(4)) == round(summ["qshare"][t] * 46), f"{pp}:{i + 1}")
    nd = next((i for i, l in enumerate(plan) if "19 is the number of" in l), 0)
    add("glyph19", "distinct first glyphs over six tables", "19", str(summ["glyphs"]), str(summ["glyphs"]) == "19", f"{pp}:{nd + 1}")
    # 4. rhos, t576.md verdict paragraph
    vi, vl = next((i, l) for i, l in enumerate(md) if l.startswith("Verdict:"))
    m = re.search(r"Spearman rho ([+-]\d\.\d\d) with opening concentration and ([+-]\d\.\d\d) with q share \(A, reported only: ([+-]\d\.\d\d) and ([+-]\d\.\d\d)\)\. "
                  r"With gamma1 and gamma2 tied, the concentration rho is ([+-]\d\.\d\d) \(A ([+-]\d\.\d\d)\)", vl)
    got = [("rho_B_conc", m.group(1), summ["rho_B"]["conc"]), ("rho_B_q", m.group(2), summ["rho_B"]["q"]), ("rho_A_conc", m.group(3), summ["rho_A"]["conc"]),
           ("rho_A_q", m.group(4), summ["rho_A"]["q"]), ("rho_B_conc_tied", m.group(5), summ["rho_B"]["conc_tied"]), ("rho_A_conc_tied", m.group(6), summ["rho_A"]["conc_tied"])]
    for cid, v, x in got:
        mine = fmt(x, 2); add(cid, cid, v, mine, mine == v, f"{mdp}:{vi + 1}", "" if mine == v else f"recount {x!r}")
    ri = next(i for i, l in enumerate(md) if l.startswith("No y entry:"))
    m = re.search(r"B edge \+(\d\.\d{3}) \((\d+\.\d)% of r2\), A \+(\d\.\d{3}) \((\d+\.\d)% of r2\)", md[ri])
    for cid, v, x, d in (("noy_B", m.group(1), med["noy", "B"], 3), ("noy_A", m.group(3), med["noy", "A"], 3)):
        mine = f"{x:.3f}"; add(cid, cid, v, mine, mine == v, f"{mdp}:{ri + 1}")
    for cid, v, x in (("noy_share_B", m.group(2), summ["noy_share_B"]), ("noy_share_A", m.group(4), summ["noy_share_A"])):
        mine = f"{x * 100:.1f}"; add(cid, cid, v, mine, mine == v, f"{mdp}:{ri + 1}")
    # 5. T571 y arms against concentration: arithmetic on the printed medians
    yi = next(i for i, l in enumerate(md) if l.startswith("T571's y arms against concentration"))
    ym = re.search(r"rho B ([+-]\d\.\d\d), A ([+-]\d\.\d\d)", md[yi])
    tb = next(i for i, l in enumerate(md) if l.startswith("### B and A edge excess by the table named"))
    yb, ya = [], []
    for i in range(tb, tb + 10):
        m = re.match(r"\| (alpha|beta1|beta2|beta3|gamma1|gamma2) \| .+? \| .+? \| [+-]\d\.\d{3} \| [+-]\d\.\d{3} \| ([+-]\d\.\d{3}) \| ([+-]\d\.\d{3}) \|", md[i])
        if m: yb.append(float(m.group(2))); ya.append(float(m.group(3)))
    c = [summ["conc"][t] for t in R.TABLES]
    for L, v, y in (("B", ym.group(1), yb), ("A", ym.group(2), ya)):
        mine = fmt(R.spearman(y, c), 2); add(f"t571y_rho_{L}", f"T571 y arms rho {L} (printed medians)", v, mine, mine == v, f"{mdp}:{yi + 1}")
    # 6. F655 key numbers and verdict rule
    fr = next(r for r in csv.reader(open(wt / "findings.csv", encoding="utf-8")) if r and r[0] == "F655")
    fl = next(i for i, l in enumerate(open(wt / "findings.csv", encoding="utf-8").read().split(NL)) if l.startswith("F655,")) + 1
    kn = fr[5]
    for t, v in re.findall(r"(gamma2|beta1|beta2|beta3|alpha|gamma1)[^+]*?(\+\.\d{3})", kn.split(";")[0]):
        mine = lead(fmt(med["r_" + t, "B"])); add(f"F655_B_{t}", f"F655 B edge r to {t}", v, mine, mine == v, f"findings.csv:{fl}")
    m = re.search(r"no y entry (\+\.\d{3}) \(A (\+\.\d{3})\)", kn)
    for cid, v, x in (("F655_noy_B", m.group(1), med["noy", "B"]), ("F655_noy_A", m.group(2), med["noy", "A"])):
        mine = lead(fmt(x)); add(cid, cid, v, mine, mine == v, f"findings.csv:{fl}")
    m = re.search(r"rho (\+\.\d\d) \(A (\+\.\d\d); (\+\.\d\d) with gamma1 and gamma2 tied.*?against q share at (-\.\d\d)", fr[4])
    for cid, v, x in (("F655_rho_B", m.group(1), summ["rho_B"]["conc"]), ("F655_rho_A", m.group(2), summ["rho_A"]["conc"]),
                      ("F655_rho_tied", m.group(3), summ["rho_B"]["conc_tied"]), ("F655_rho_q", m.group(4), summ["rho_B"]["q"])):
        mine = lead(fmt(x, 2)); add(cid, cid, v, mine, mine == v, f"findings.csv:{fl}")
    # 7. verdict rule on my numbers
    rc, rq = summ["rho_B"]["conc"], summ["rho_B"]["q"]
    mine = "refuted" if rc <= .2 else "favored" if rc >= .8 and rc - rq >= .2 else "undecided"
    add("verdict_rule", "T576 verdict from my rho", "refuted", mine, mine == "refuted", f"{mdp}:{vi + 1}")
    # 8. prose gap
    pg = next(i for i, l in enumerate(plan) if "differ by 0.000015" in l)
    mine = f"{summ['gap']:.6f}"
    add("gap_prose", "gamma1 - gamma2 concentration, prose", "0.000015", mine, mine == "0.000015", f"{pp}:{pg + 1}",
        "" if mine == "0.000015" else f"unrounded {summ['gap']!r}; printed 6-decimal values give 0.000014; text slip, decides no rank; same prose at results/t576/t576.md:97, scripts/t576_report.py:64 and findings.csv:656")
    # 9. own draws: judged value within 3 SE of my own independent draws
    for r in rows:
        d = abs(float(r["excess"]) - float(r["own_mean"])); se = float(r["own_se"])
        add(f"mc_{r['file']}", f"{r['file']} judged excess vs own draws", f"{float(r['excess']):+.5f}", f"{float(r['own_mean']):+.5f} se {se:.5f}", d <= 3 * se, "gates.edge_excess seed 0, 20 reps",
            "" if d <= 3 * se else f"{r['file']}.lines.jsonl: |diff| {d:.5f} > 3 se {3 * se:.5f}")
    outdir.mkdir(parents=True, exist_ok=True)
    keys = list(checks[0])
    with open(outdir / "checks.csv", "w", encoding="utf-8", newline=NL) as f:
        w = csv.writer(f, lineterminator=NL); w.writerow(keys)
        for c in checks: w.writerow([c[k] for k in keys])
    bad = [c for c in checks if c["match"] != "yes"]
    print(len(checks), "checks;", len(bad), "differ")
    for c in bad: print(c["id"], c["reviewed"], c["recount"], c["reviewed_at"], c["case"])


if __name__ == "__main__":
    main(*sys.argv[1:4])
