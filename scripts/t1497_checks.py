"""T1497 checks: logged values against the recount. Usage: t1497_checks.py OUTDIR"""
import csv, json, statistics, sys
from pathlib import Path

OUT = Path(sys.argv[1])
R = json.loads((OUT / "recount.json").read_text())
SD = statistics.stdev
LOGGED = {  # words, exact, one-off, excess
    "apicius": (7733, "0.20", "0.58", "+0.2"), "macer": (13967, "0.00", "0.88", "-0.1"),
    "dioscorides": (30000, "0.34", "1.65", "+0.9"), "iuratus": (30000, "0.05", "1.98", "+0.8"),
    "genealogies": (5209, "0.16", "0.49", "-0.5"), "census": (3923, "0.00", "0.09", "-0.7"),
    "psalms": (2230, "0.00", "0.04", "-1.5"), "narrative": (30000, "0.05", "0.33", "-0.0"),
}
rows = []


def add(name, logged, value, tol, deciding, passed):
    rows.append((name, logged, value, tol, "yes" if deciding else "no", "yes" if passed else "no"))


def exact(name, logged, value, fmt="{:.2f}", deciding=True):
    got = fmt.format(value)
    add(name, logged, got, "exact", deciding, got == logged)


def drawn(name, logged, value, se, places, deciding=True, fmt=None):
    tol = 4 * 2**0.5 * se + 0.5 * 10**-places
    got = (fmt or f"{{:.{places}f}}").format(value)
    add(name, logged, got, f"{tol:.3f}", deciding, abs(value - float(logged)) <= tol)


for t, (w, e, o, x) in LOGGED.items():
    m = R["texts"][t]
    add(f"{t} words", w, m["words"], "exact", True, w == m["words"])
    exact(f"{t} exact ratio", e, m["exact"])
    drawn(f"{t} one-off ratio", o, m["one"], SD(m["seeds"]), 2)
    drawn(f"{t} excess within 10 (points)", x, m["excess"], m["sd"] / 5**0.5, 1, fmt="{:+.1f}")
    add(f"{t} both in band", "no", "yes" if m["in_band"] else "no", "exact", True, not m["in_band"])

v = R["voynich"]["delete"]
for label, loader, deciding in (("", "delete", True), (" (braces kept, beside)", "keep", False)):
    u = R["voynich"][loader]
    for i, end in enumerate(("low", "high")):
        exact(f"band repeats {end}{label}", ("0.89", "1.60")[i], u["band"]["exact"][i], deciding=deciding)
        drawn(f"band one-off {end}{label}", ("1.00", "1.70")[i], u["band"]["one"][i],
              SD(x[i] for x in u["band_seeds"]), 2, deciding)
    for L, logged in (("A", "+2.4"), ("B", "+2.8")):
        drawn(f"Voynich {L} excess (points){label}", logged, u[L]["excess"], u[L]["sd"] / 5**0.5, 1, deciding, "{:+.1f}")

t = R["texts"]
add("verdict call: genres with both ratios in band", 0, sum(m["in_band"] for m in t.values()), "exact", True,
    not any(m["in_band"] for m in t.values()))
for name, logged, value in (
        ("F057 Apicius repeats", "0.20", t["apicius"]["exact"]), ("F057 Macer repeats", "0.00", t["macer"]["exact"]),
        ("F057 Dioscorides repeats", "0.34", t["dioscorides"]["exact"]), ("F057 Liber iuratus repeats", "0.05", t["iuratus"]["exact"]),
        ("F057 lists low", "0.00", min(t[k]["exact"] for k in ("genealogies", "census", "psalms"))),
        ("F057 lists high", "0.16", max(t[k]["exact"] for k in ("genealogies", "census", "psalms"))),
        ("F057 band low", "0.89", v["band"]["exact"][0]), ("F057 band high", "1.60", v["band"]["exact"][1])):
    exact(name, logged, value)
drawn("F057 Dioscorides one-off", "1.65", t["dioscorides"]["one"], SD(t["dioscorides"]["seeds"]), 2)
drawn("F057 Liber iuratus one-off", "1.98", t["iuratus"]["one"], SD(t["iuratus"]["seeds"]), 2)
lo, hi = v["band"]["one"]
add("F057 Dioscorides one-off in band", "yes", "yes" if lo <= t["dioscorides"]["one"] <= hi else "no", "exact", True,
    lo <= t["dioscorides"]["one"] <= hi)
add("F057 list text sizes (thousand words)", "2-5",
    f'{min(t[k]["words"] for k in ("genealogies", "census", "psalms")) // 1000}-{max(t[k]["words"] for k in ("genealogies", "census", "psalms")) // 1000}',
    "exact", False, True)
exact("T048 row Voynich repeats ratio A", "1.25", v["A"]["exact"], deciding=False)
exact("T048 row Voynich one-off low", "1.2", v["B"]["one"], "{:.1f}", False)
exact("T048 row Voynich one-off high", "1.5", v["A"]["one"], "{:.1f}", False)

with open(OUT / "checks.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(("name", "T048", "recount", "tolerance", "deciding", "pass"))
    w.writerows(rows)
dec = [r for r in rows if r[4] == "yes"]
print(f"deciding {sum(r[5] == 'yes' for r in dec)}/{len(dec)}; all {sum(r[5] == 'yes' for r in rows)}/{len(rows)}")
for r in rows:
    if r[5] == "no" or (r[1] != r[2] and str(r[1]) != str(r[2])):
        print("differs:", r)
