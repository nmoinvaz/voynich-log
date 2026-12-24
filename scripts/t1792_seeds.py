"""The gate under hash seeds 0 to 4 and what differs; writes results/t1792/spread.md.
Usage: python3.14 -B -s scripts/t1792_seeds.py WORKDIR   (WORKDIR/hK holds seed K's run; missing ones are run)"""
import hashlib, json, os, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "results/t1792"
DRIFT = "sc:drift"


def leaves(x, path=()):
    if isinstance(x, dict):
        for k, v in x.items(): yield from leaves(v, (*path, k))
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from leaves(v, (*path, str(i)))
    else:
        yield path, x


def main():
    work = Path(sys.argv[1])
    files = {0: OUT / "gate.json"}
    for k in (1, 2, 3, 4):
        d = work / f"h{k}"
        files[k] = d / "gate.json"
        if files[k].exists(): continue
        d.mkdir(parents=True, exist_ok=True)
        with open(d / "gate.txt", "w") as log:
            p = subprocess.run([sys.executable, "-B", "-s", str(HERE / "t1792_run.py"), "gate", str(d)],
                               env={**os.environ, "PYTHONHASHSEED": str(k)}, stdout=log, stderr=subprocess.STDOUT)
        print("seed", k, "exit", p.returncode, flush=True)
        if p.returncode: sys.exit(1)

    data = {k: json.loads(f.read_text()) for k, f in files.items()}
    flat = {k: dict(leaves(v)) for k, v in data.items()}
    assert all(v.keys() == flat[0].keys() for v in flat.values())
    differ = [p for p in flat[0] if len({json.dumps(v[p]) for v in flat.values()}) > 1]
    other = [p for p in differ if DRIFT not in p]

    md = ["# T1792 gate under hash seeds 0 to 4", "", "| seed | sha256 of gate.json | gate.txt same as seed 0 | gate passed |",
          "|---:|---|---|---|"]
    log0 = (OUT / "gate.txt").read_text()
    for k, f in files.items():
        log = log0 if k == 0 else (f.parent / "gate.txt").read_text()
        md.append(f"| {k} | `{hashlib.sha256(f.read_bytes()).hexdigest()[:16]}` | {'yes' if log == log0 else 'no'} "
                  f"| {'yes' if data[k]['passed'] else 'no'} |")
    md += ["", f"Values that differ between seeds: {len(differ)}. Outside `{DRIFT}`: {len(other)}.", "",
           "| section | drift values | texts | largest rho max - min | texts where p differs | largest p max - min "
           "| texts where the drift verdict (rho >= .1, p < .01) flips |", "|---|---|---:|---:|---:|---:|---:|"]
    for s in ("B", "A"):
        texts = data[0]["sections"][s]["texts"]
        rho, p, flips = [], [], 0
        for t in texts:
            v = [data[k]["sections"][s]["texts"][t]["traits"][DRIFT] for k in files]
            rho.append(max(x[0] for x in v) - min(x[0] for x in v))
            p.append(max(x[1] for x in v) - min(x[1] for x in v))
            flips += len({x[0] >= .1 and x[1] < .01 for x in v}) > 1
        md.append(f"| {s} | rho, p | {len(texts)} | {max(rho):.5f} | {sum(x > 0 for x in p)} | {max(p):.4f} | {flips} |")
    md.append("")
    (OUT / "spread.md").write_text("\n".join(md))
    print("\n".join(md))
    for path in other[:20]: print("other difference:", ".".join(path))


if __name__ == "__main__":
    main()
