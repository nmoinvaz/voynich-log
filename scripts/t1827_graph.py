"""T1827: graph of the measured CPU seconds of one restart per machine, against T1820's assumed rates.

Writes results/t1827/rates.svg from rates.csv and machines.csv."""
import csv, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data_graphs as g  # noqa: E402

RESULTS = HERE.parent / "results/t1827"
KEYS = {"one": ("key one", g.SERIES[0]), "two": ("key two", g.SERIES[1])}
# t1820_window.RATE: CPU seconds per word per restart
ASSUMED = {"one": 284 / 23000, "two": 1.25 * 284 / 23000}


def read(name):
    with open(RESULTS / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


rates = {(r["machine"], r["key"]): r for r in read("rates.csv")}
machines = read("machines.csv")
words = int(next(iter(rates.values()))["words"])
assumed = {k: v * words for k, v in ASSUMED.items()}
top_value = max([float(r["cpu_s"]) for r in rates.values()] + list(assumed.values()))
step = g.nice_step(top_value, 5)
hi = step * (int(top_value * 1.12 / step) + 1)

svg = g.Svg(820)
svg.text(18, 26, "One full restart on each machine that will run the window", 17, g.INK, weight="bold")
svg.text(18, 48, f"CPU seconds (user + system) for restart 0 of latin-control-B, {words:,} words, at the window's schedule.")
svg.text(18, 66, "Dashed lines are the rates T1820 assumed for this size. One timing per bar, one solver at a time.")
left, top, width, height = 200, 108, 500, 52 * len(machines)
xmap, ymap = g.axes(svg, left, top, width, height, (0, hi), (0, len(machines)),
                    "CPU seconds per restart, lower is better", "machine",
                    xfmt=lambda v: f"{v:g}", yfmt=lambda v: " " * 22)
for i, m in enumerate(machines):
    mid = ymap(len(machines) - .5 - i)
    svg.text(left - 8, mid + 4, m["machine"], anchor="end")
    for j, (key, (name, color)) in enumerate(KEYS.items()):
        value = float(rates[m["machine"], key]["cpu_s"])
        y = mid - 18 + 19 * j
        svg.add(f'<path d="{g.bar_path(left, y, xmap(value) - left, 17)}" fill="{color}">'
                f'<title>{m["machine"]}, {name}: {value:.1f} s at load {m["load1"]} on {m["nproc"]} threads</title></path>')
        svg.text(xmap(value) + 6, y + 13, f"{value:.0f}", size=11, fill=g.INK, tabular=True)
for key, (name, color) in KEYS.items():
    x = xmap(assumed[key])
    svg.add(f'<line x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{top + height}" stroke="{color}" stroke-width="1.5" '
            f'stroke-dasharray="5 4"><title>T1820 assumed, {name}: {assumed[key]:.1f} s</title></line>')
    svg.text(x, top - 6, f"{assumed[key]:.0f}", size=11, fill=g.INK, anchor="middle", tabular=True)
g.legend(svg, left + width, 90, list(KEYS.values()))
g.better_hint(svg, left, top, width, height, "axis", label="faster", reverse=True)
spread = [f"dh370-fedora was busy: load {m['load1']} on {m['nproc']} threads" for m in machines
          if float(m["load1"]) > int(m["nproc"]) / 2]
bottom = g.footnote(svg, ["gibbs_t1801, gibbs_t1818 at 4025bf20, t1827_timing.sh"],
                    "sprites: AMD EPYC, 8 vCPU, rustc 1.99.1; dh370-fedora: i7-8700, 12 threads, rustc 1.100.1",
                    spread, top + height + 44, "https://github.com/nmoinvaz/voynich-log")
(RESULTS / "rates.svg").write_text(svg.finish(bottom))
print("| machine | key one | key two |\n|---|---:|---:|")
for m in machines:
    print(f"| {m['machine']} | " + " | ".join(f"{float(rates[m['machine'], k]['cpu_s']):.1f}" for k in KEYS) + " |")
print(f"| T1820 assumed | {assumed['one']:.1f} | {assumed['two']:.1f} |")
