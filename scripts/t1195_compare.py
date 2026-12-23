"""Compares the T859 replay with T859's committed files, README and F945.
Writes results/t1195/{files,compared}.csv and replay/texts.sha256."""
import csv
import hashlib
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OLD, NEW = ROOT / "results/t859", ROOT / "results/t1195/replay"
OUT = ROOT / "results/t1195"
CELLS = ("IT2a-A", "IT2a-B", "ZL3b-A", "ZL3b-B")


def read(path):
    with open(path, newline="") as f:
        return list(csv.reader(f))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def files():
    names = ["nullsd.csv", "gates.csv", "controls.csv", "determinism.csv", "control.svg"]
    names += [f"gates_{c}.csv" for c in CELLS] + [f"controls_part{k}of4.csv" for k in range(4)]
    pairs = [(n, n) for n in names]
    logs = ["nullsd"] + [f"{p}{k}" for p in ("gates", "gates_ref", "controls") for k in range(4)]
    pairs += [(f"logs/{n}.log", f"logs/{n}.log") for n in logs]
    return [(o, "identical" if (OLD / o).read_bytes() == (NEW / n).read_bytes() else "DIFFERS", sha(NEW / n)) for o, n in pairs]


def pre_fix_rows():
    """The rows of the pre-fix outputs that the calibration fix does not touch."""
    out = []
    for c in CELLS:
        old = [r for r in read(OLD / f"logs/ref_first/gates_{c}.csv") if r[1] != "ref"]
        new = [r for r in read(NEW / f"gates_{c}.csv") if r[1] != "ref"]
        out.append((f"logs/ref_first/gates_{c}.csv law, rev, scr rows", len(old), len(new), old == new))
    keep = lambda rows: [r for r in rows if r[1] not in ("refuted-reachable", "m-ref")]
    old, new = keep(read(OLD / "logs/gates_first_merge.csv")), keep(read(NEW / "gates.csv"))
    out.append(("logs/gates_first_merge.csv non-refuted rows", len(old), len(new), old == new))
    return out


def numbers():
    """(source, item, stated in T859, replayed)"""
    null = {r["cell"]: r for r in csv.DictReader(open(NEW / "nullsd.csv"))}
    gates = {(r["cell"], r["gate"]): r for r in csv.DictReader(open(NEW / "gates.csv"))}
    ctl = {r["control"]: r for r in csv.DictReader(open(NEW / "controls.csv"))}
    nat = [r for k in range(4) for r in read(NEW / f"controls_part{k}of4.csv") if r[0] == "nat"]
    rho = lambda rows: [float(r[5]) for r in rows]
    reversed_ = lambda rows: sum(float(r[5]) < 0 and float(r[7]) <= .0025 for r in rows)
    means = {l: statistics.mean(rho(r for r in nat if r[1] == l)) for l in {r[1] for r in nat}}
    lo, hi = min(means, key=means.get), max(means, key=means.get)
    calls = lambda g: ", ".join(gates[c, g]["calls"] for c in CELLS)
    span = lambda g: f"{min(int(gates[c, g]['calls']) for c in CELLS)} to {max(int(gates[c, g]['calls']) for c in CELLS)}"
    mean_sd = lambda key, size: f"{statistics.mean(float(null[f'{r}-{size}'][key]) for r in ('IT2a', 'ZL3b')):.3f}"
    out = [
        ("README", "permutation null sd, A / B", ".056 / .041", f"{mean_sd('perm_null_sd', 'A')} / {float(null['IT2a-B']['perm_null_sd']):.3f}".replace("0.", ".")),
        ("README", "interval sd, A / B", ".068 / .048", f"{mean_sd('boot_sd', 'A')} / {float(null['IT2a-B']['boot_sd']):.3f}".replace("0.", ".")),
        ("README", "plant-law per cell", "990, 981, 976, 981", calls("plant-law")),
        ("README", "plant-reverse per cell", "993, 988, 980, 969", calls("plant-reverse")),
        ("README", "scramble supported/reversed per cell", "2/4, 5/8, 1/1, 5/2",
         ", ".join(f"{gates[c, 'scramble-supported']['calls']}/{gates[c, 'scramble-reversed']['calls']}" for c in CELLS)),
        ("README", "refuted band reached, of 200", "185, 200, 194, 200", calls("refuted-reachable")),
        ("README, F945", "swap exact, all four cells", "pass", "pass" if all(gates[c, "swap"]["result"] == "pass" for c in CELLS) else "FAIL"),
        ("README, F945", "natural stretches called supported, of 190", "0", ctl["natural-called-supported"]["calls"]),
        ("README, F945", "bar for supported stretches", "152", ctl["natural-called-supported"]["bar"]),
        ("README, F945", "permuted false supported / reversed, of 1,900", "4 / 4",
         f"{ctl['permuted-supported']['calls']} / {ctl['permuted-reversed']['calls']}"),
        ("README, F945", "permuted plus reverse plant, of 1,000", "979", ctl["permuted-plus-reverse-plant"]["calls"]),
        ("README, F945", "Bible median rho_c", "-.090", f"{statistics.median(rho(nat)):.3f}".replace("0.", ".", 1)),
        ("README", "refuted bound", "+.20", f"+{float(ctl['bible-median-rho_c']['bar']):.2f}".replace("0.", ".", 1)),
    ]
    stated = {"A": ("95", "-.106", "-.338", ".104", "9", "29"), "B": ("95", "-.072", "-.233", ".091", "22", "19")}
    for size, old in stated.items():
        rows = [r for r in nat if r[2] == size]
        v = rho(rows)
        f = lambda x: f"{x:.3f}".replace("0.", ".", 1)
        new = (str(len(rows)), f(statistics.median(v)), f(min(v)), f(max(v)), str(sum(x > 0 for x in v)), str(reversed_(rows)))
        for item, o, n in zip(("stretches", "median rho_c", "min", "max", "rho_c > 0", "called reversed"), stated[size], new):
            out.append(("README" + (", F945" if item == "median rho_c" else ""), f"size {size}: {item}", o, n))
    out += [
        ("F945", "stretches called reversed", "48", str(reversed_(nat))),
        ("README", "lowest language mean", "-.18 Spanish", f"{means[lo]:.2f} {lo}".replace("0.", ".", 1)),
        ("README", "highest language mean", "0 Albanian", f"{means[hi]:.0f} {hi}".replace("-0", "0")),
        ("README, F945", "language means above 0", "0", str(sum(m > 0 for m in means.values()))),
        ("F945", "plant-law range", "976 to 990", span("plant-law")),
        ("F945", "plant-reverse range", "969 to 993", span("plant-reverse")),
        ("F945", "largest scramble count", "8",
         str(max(int(gates[c, g]["calls"]) for c in CELLS for g in ("scramble-supported", "scramble-reversed")))),
    ]
    return out, means


if __name__ == "__main__":
    fs = files()
    pre = pre_fix_rows()
    nums, means = numbers()
    with open(OUT / "files.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["file", "result", "replay_sha256"])
        w.writerows(fs)
    with open(OUT / "compared.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["source", "item", "t859", "replay", "result"])
        w.writerows([*r, "same" if r[2] == r[3] else "DIFFERS"] for r in nums)
    big = [p for p in sorted(NEW.rglob("*")) if p.is_file() and p.stat().st_size > 100_000]
    (NEW / "texts.sha256").write_text("".join(f"{sha(p)}  {p.relative_to(NEW)}\n" for p in big))
    print(sum(r[1] == "identical" for r in fs), "of", len(fs), "files identical")
    for name, a, b, ok in pre:
        print(name, a, b, "same" if ok else "DIFFERS")
    print(sum(r[2] == r[3] for r in nums), "of", len(nums), "numbers same")
    for r in nums:
        if r[2] != r[3]:
            print("DIFF", r)
    print("positive means", {l: round(m, 4) for l, m in means.items() if m > 0})
