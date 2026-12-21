import subprocess, sys, statistics, os, re
sp, tag, moves, noise = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]; bins = sys.argv[5:]
f = open(f"{sp}/bench/{tag}.body").read().split(" ", 5); f[3], f[4] = moves, "1"; body = " ".join(f)
cyc = {b: [] for b in bins}; out = {}
for r in range(6):
    for b in (bins if r % 2 == 0 else bins[::-1]):
        p = subprocess.run(["nice", "-n", "10", "/usr/bin/time", "-l", b], input=body, capture_output=True, text=True, env={**os.environ, "VOYNICH_INIT_NOISE": noise})
        cyc[b].append(int(re.search(r"(\d+)\s+cycles elapsed", p.stderr).group(1))); out.setdefault(b, p.stdout)
ref = out[bins[0]]
print(tag, noise, moves, " ".join(f"{statistics.median(cyc[b]) / 1e9:.2f}G" + ("" if out[b] == ref else "!DIFF") for b in bins))
