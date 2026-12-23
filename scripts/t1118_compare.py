"""Compares the T718 replay with results/t718.
Usage: t1118_compare.py REPO   writes results/t1118/{files.md, compare.csv, quoted.md} and prints the totals."""
import collections, csv, json, math, re, statistics, sys
from pathlib import Path

REPO = Path(sys.argv[1]).resolve()
OLD, OUT = REPO / "results/t718", REPO / "results/t1118"
NEW = OUT / "replay"
INPUTS = {"plan.md", "plan.sha256"}
BY_HAND = {"ORDER.md", "REPORT.md"}


def untimed(text):
    return [re.sub(r" \d+s$", "", ln) for ln in text.splitlines()]


def unhosted(text):
    return [ln for ln in text.splitlines() if not re.search(r"Apple|Intel|AMD|Linux|macOS|GHz|cores", ln)]


def rounded(text):
    return [re.sub(r"-?\d+\.\d{9,}", lambda m: f"{float(m[0]):.10g}", ln) for ln in untimed(text)]


def leaves(x, key=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, f"{key}.{k}" if key else str(k))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, f"{key}[{i}]")
    else:
        yield key, x


def same(a, b):
    return type(a) is type(b) and (a == b or (isinstance(a, float) and math.isnan(a) and math.isnan(b)))


def rel_diff(a, b):
    if type(a) is float and type(b) is float:
        return abs(a - b) / max(abs(a), abs(b))
    return math.inf


files, rows = [], []
for old in sorted(p for p in OLD.rglob("*") if p.is_file()):
    rel = old.relative_to(OLD).as_posix()
    if rel in BY_HAND or rel == "logs/report.err":
        continue
    new = NEW / rel
    if not new.exists():
        files.append((rel, "missing", "", "", ""))
        continue
    identical = old.read_bytes() == new.read_bytes()
    n = equal = worst = ""
    if rel.endswith(".json"):
        a, b = dict(leaves(json.loads(old.read_text()))), dict(leaves(json.loads(new.read_text())))
        keys = list(a) + [k for k in b if k not in a]
        n = equal = worst = 0
        for k in keys:
            ok = k in a and k in b and same(a[k], b[k])
            rows.append((rel, k, a.get(k), b.get(k), int(ok)))
            n += 1
            equal += ok
            if not ok:
                worst = max(worst, rel_diff(a.get(k), b.get(k)))
    note = "input copy" if rel in INPUTS else "identical" if identical else "differs"
    if not identical and rel.endswith(".log") and untimed(old.read_text()) == untimed(new.read_text()):
        note = "identical but for run times"
    elif not identical and rel.endswith(".log") and rounded(old.read_text()) == rounded(new.read_text()):
        note = "equal to 10 significant digits"
    if not identical and rel.endswith(".svg") and unhosted(old.read_text()) == unhosted(new.read_text()):
        note = "identical but for the host line"
    files.append((rel, note, n, equal, f"{worst:.0e}" if worst else ""))

(OUT / "files.md").write_text("\n".join(["| File under results/t718 | Bytes | JSON values | Bit equal | Largest relative difference |", "|---|---|---:|---:|---:|"]
                                        + [f"| {f} | {s} | {n} | {e} | {d} |" for f, s, n, e, d in files]) + "\n")
with open(OUT / "compare.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(("file", "key", "t718", "replay", "equal"))
    w.writerows(rows)


# ---------- numbers quoted in REPORT.md, plan.md's addenda and F873, from the replayed files ----------

def j(name):
    return json.loads((NEW / name).read_text())


quoted = []


def q(source, what, logged, got):
    quoted.append((source, what, logged, got, "yes" if logged == got else "NO"))


sc = {r: j(f"score_{r}.json") for r in ("ZL3b", "IT2a")}
for r, c1, c3 in (("ZL3b", "untestable", "shared"), ("IT2a", "untestable", "untestable")):
    q("F873", f"{r} item 1 call", c1, sc[r]["calls"]["1"])
    q("F873", f"{r} item 3 call", c3, sc[r]["calls"]["3"])
q("F873", "ZL3b hands passing the item 3 gate and above the bar", "1 2 3",
  " ".join(c for c in "123" if sc["ZL3b"]["cells"][c]["gate3"] and sc["ZL3b"]["cells"][c]["present3"]))
q("F873", "IT2a hands passing the item 3 gate", "2", " ".join(c for c in "123" if sc["IT2a"]["cells"][c]["gate3"]))
for c, v in (("1", "15"), ("2", "19"), ("3", "14")):
    q("F873", f"IT2a hand {c} item 3 half plants found of 20", v, str(sc["IT2a"]["cells"][c]["detected3"]))
for c, v in (("2", "3"), ("3", "1")):
    q("REPORT", f"IT2a hand {c} item 1 half plants found of 20", v, str(sc["IT2a"]["cells"][c]["detected1"]))
for r, v in (("ZL3b", "+0.18"), ("IT2a", "+0.22")):
    q("F873", f"{r} hand 2 item 1 gain", v, f"{sc[r]['cells']['2']['v1']:+.2f}")
    q("REPORT", f"{r} hand 2 passes the item 1 gate", "False", str(sc[r]["cells"]["2"]["gate1"]))
for r, items in (("ZL3b", ("1_A", "1_B")), ("IT2a", ("1_A",))):
    for k in items:
        q("F873", f"{r} item {k} half plant calibrates within 10%", "False", str(j(f"calib_{r}_{k}.json")["ok"]))
q("REPORT", "IT2a item 1 B calibrates", "True", str(j("calib_IT2a_1_B.json")["ok"]))

CAL = {("ZL3b", "3_A"): ("0.516", 2, "3.106", "3.075", "1.01"), ("ZL3b", "3_B"): ("0.261", 1, "5.811", "5.925", "0.98"),
       ("ZL3b", "1_A"): ("0.005", 3, "1.190", "1.007", "1.18"), ("ZL3b", "1_B"): ("0.040", 3, "0.350", "0.243", "1.44")}
for (r, k), (qq, n, pm, tg, ratio) in CAL.items():
    c = j(f"calib_{r}_{k}.json")
    last = c["checks"][-1]
    q("plan addendum 1", f"{r} {k} q / checks / planted / halfway / ratio", f"{qq} / {n} / {pm} / {tg} / {ratio}",
      f"{c['q']:.3f} / {len(c['checks'])} / {last['plant_mean']:.3f} / {last['target']:.3f} / {last['ratio']:.2f}")
for k, qq, n in (("3_A", "0.518", 1), ("3_B", "0.257", 1), ("1_A", "0.198", 3), ("1_B", "0.042", 1)):
    c = j(f"calib_IT2a_{k}.json")
    q("plan addendum 2", f"IT2a {k} q / checks", f"{qq} / {n}", f"{c['q']:.3f} / {len(c['checks'])}")
q("REPORT", "IT2a 1 A planted / halfway", "4.19", f"{j('calib_IT2a_1_A.json')['checks'][-1]['ratio']:.2f}")
last = j("calib_IT2a_1_B.json")["checks"][-1]
q("plan addendum 2", "IT2a 1 B planted / target", "0.161 / 0.165", f"{last['plant_mean']:.3f} / {last['target']:.3f}")

a = [c["base_mean"] for c in j("calib_ZL3b_1_A.json")["checks"]]
q("plan addendum 1", "pooled A item 1 base means, range", "1.1 to 1.4", f"{min(a):.1f} to {max(a):.1f}")
pool = j("calib_ZL3b_1_A.json")["checks"][-1]["base"]
q("plan addendum 1", "pooled A item 1 base median / sd (last check's 100 bases)", "0.9 / 1.7", f"{statistics.median(pool):.1f} / {statistics.stdev(pool):.1f}")
poolb = j("calib_ZL3b_1_B.json")["checks"][-1]["base"]
q("plan addendum 1", "pooled B item 1 base sd (last check's 100 bases)", "0.6", f"{statistics.stdev(poolb):.1f}")
curve = j("calib_ZL3b_1_B.json")["search"]["curve"]
q("plan addendum 1", "pooled B item 1 mean at q .125 / .25", "1.2 / 4.4", f"{curve['0.125']:.1f} / {curve['0.25']:.1f}")

ex = j("expected.json")
EXP = {"ZL3b_3_1": ("0.96", "0.93", "0.99"), "ZL3b_3_2": ("1.00", "0.99", "1.00"), "ZL3b_3_3": ("1.00", "0.99", "1.00"),
       "IT2a_3_1": ("0.88", "0.84", "0.78"), "IT2a_3_2": ("1.00", "0.98", "1.00"), "IT2a_3_3": ("1.00", "0.98", "1.00"),
       "IT2a_1_2": ("0.22", "0.22", "0.00"), "IT2a_1_3": ("0.22", "0.22", "0.00")}
for k, v in EXP.items():
    e = ex[k]
    q("plan addenda", f"expected {k}: pooled share / cell share / chance", " / ".join(v),
      f"{e['pooled_share']:.2f} / {e['cell_share']:.2f} / {e['pass_chance']:.2f}")

X = {r: j(f"explore_{r}.json") for r in ("ZL3b", "IT2a")}
for r, z, zb, g, gb, mg, med1, mz, med3 in (("ZL3b", "5.35", "0.83", "+0.61", "+0.75", "+0.08", "+0.76", "4.44", "5.83"),
                                          ("IT2a", "5.16", "1.27", "+0.90", "+0.24", "+0.07", "+0.83", "4.82", "5.53")):
    w, m = X[r]["without_M"], X[r]["M"]
    q("REPORT", f"{r} without quire M: item 3 z / own bar", f"{z} / {zb}", f"{w['v3']:.2f} / {w['bar3_own']:.2f}")
    q("REPORT", f"{r} without quire M: item 1 gain / hand 2's bar", f"{g} / {gb}", f"{w['v1']:+.2f} / {w['bar1_hand2']:+.2f}")
    q("REPORT", f"{r} quire M item 1 gain / median of draws", f"{mg} / {med1}", f"{m['v1']:+.2f} / {m['median1']:+.2f}")
    q("REPORT", f"{r} quire M item 3 z / median of draws", f"{mz} / {med3}", f"{m['v3']:.2f} / {m['median3']:.2f}")
    q("F873", f"{r} draws at or above quire M, item 3 / item 1", "16 / 20",
      f"{round(m['frac_draws_ge3'] * 20)} / {round(m['frac_draws_ge1'] * 20)}")
for r in ("ZL3b", "IT2a"):
    q("F873", f"{r} per-hand values match T689", "True", str(j(f"repro_hands_{r}.json")["ok"]))
    q("plan", f"{r} pooled repro", "True", str(j(f"repro_{r}.json")["ok"]))

made = set((NEW / "t718.md").read_text().splitlines())
table = [ln for ln in (OLD / "REPORT.md").read_text().split("## ZL3b: calibration", 1)[1].splitlines() if ln.startswith("|")]
q("REPORT", "table lines of the calibration, cell and quire M sections found in the replayed t718.md", str(len(table)),
  str(sum(ln in made for ln in table)))

(OUT / "quoted.md").write_text("\n".join(["| Source | Number | Logged | Replay | Equal |", "|---|---|---|---|---|"]
                                         + ["| " + " | ".join(r) + " |" for r in quoted]) + "\n")
tally = collections.Counter(f[1] for f in files)
print("files", dict(tally))
print("json values", len(rows), "equal", sum(r[4] for r in rows))
exact = [r for r in rows if type(r[2]) is not float]
print("counts, calls, flags and names", len(exact), "equal", sum(r[4] for r in exact))
print("largest relative float difference", max((rel_diff(r[2], r[3]) for r in rows if not r[4]), default=0))
print("quoted", len(quoted), "equal", sum(r[4] == "yes" for r in quoted))
for r in quoted:
    if r[4] != "yes":
        print("NOT EQUAL", r)
