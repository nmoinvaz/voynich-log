"""T989 benchmark driver (results/t989/plan.md). Standard library only.
  t989_bench.py ident BIN BENCH OUT [SEEDS]      run BIN on every case and seed; write OUT/<case>.s<seed>.out and OUT/sums.txt
  t989_bench.py time OLD NEW BENCH OUT [PAIRS]   paired runs, alternating order; user+sys seconds per run to OUT/times.csv, medians printed
  t989_bench.py same SUMS_A SUMS_B               compare two sums.txt files
BENCH holds p1.in p2.in p3.in and the .lp tables made by t989_capture.py. Cases: p1a (p1, noise 1e-3), p1b (p1, noise 0), p2, p3."""
import hashlib, os, statistics, subprocess, sys
from pathlib import Path

CASES = {"p1a": ("p1", "0.001"), "p1b": ("p1", "0"), "p2": ("p2", "0.001"), "p3": ("p3", "0.001")}


def body(bench, prob, seed):
    t = (Path(bench) / f"{prob}.in").read_text().split(" ", 12)
    t[5], t[11] = str(seed), str(Path(bench) / f"{prob}.lp")
    return " ".join(t).encode()


def run(binary, data, noise):
    env = {**os.environ, "VOYNICH_INIT_NOISE": noise}
    p = subprocess.Popen(["nice", "-n", "10", binary], stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=env)
    p.stdin.write(data); p.stdin.close(); out = p.stdout.read(); _, st, ru = os.wait4(p.pid, 0)
    assert os.WIFEXITED(st) and os.WEXITSTATUS(st) == 0, f"exit status {st}"
    return out, ru.ru_utime + ru.ru_stime


def ident(binary, bench, out, seeds=5):
    out = Path(out); out.mkdir(parents=True, exist_ok=True); lines = []
    for case, (prob, noise) in CASES.items():
        for s in range(seeds):
            o, _ = run(binary, body(bench, prob, s), noise)
            (out / f"{case}.s{s}.out").write_bytes(o); lines.append(f"{hashlib.sha256(o).hexdigest()}  {case}.s{s}  {o.split(b"\n")[0].decode()}")
    (out / "sums.txt").write_text("\n".join(lines) + "\n"); print("\n".join(lines))


def timing(old, new, bench, out, pairs=9):
    out = Path(out); out.mkdir(parents=True, exist_ok=True); rows = ["case,pair,seed,old_s,new_s,same"]; res = {}
    for case, (prob, noise) in CASES.items():
        d = []
        for k in range(pairs):
            s = k % 5; data = body(bench, prob, s); t = {}; o = {}
            for name in (("old", "new") if k % 2 == 0 else ("new", "old")):
                o[name], t[name] = run(old if name == "old" else new, data, noise)
            rows.append(f"{case},{k},{s},{t['old']:.3f},{t['new']:.3f},{int(o['old'] == o['new'])}"); d.append((t["old"], t["new"]))
        mo, mn = statistics.median(a for a, _ in d), statistics.median(b for _, b in d)
        res[case] = (mo, mn, 100 * (mn - mo) / mo); print(f"{case}: old {mo:.3f} s, new {mn:.3f} s, {res[case][2]:+.1f}%")
    (out / "times.csv").write_text("\n".join(rows) + "\n")


if __name__ == "__main__":
    c, a = sys.argv[1], sys.argv[2:]
    if c == "ident": ident(a[0], a[1], a[2], int(a[3]) if len(a) > 3 else 5)
    elif c == "time": timing(a[0], a[1], a[2], a[3], int(a[4]) if len(a) > 4 else 9)
    elif c == "same":
        x, y = Path(a[0]).read_text().split("\n"), Path(a[1]).read_text().split("\n"); bad = [p for p, q in zip(x, y) if p != q]
        print("identical" if not bad and len(x) == len(y) else f"DIFFERENT {len(bad)} lines: {bad[:3]}")
