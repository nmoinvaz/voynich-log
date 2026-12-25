"""Build under five hash seeds and compare (run), or scan the result files for text (scan)."""
import os
import re
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1802_consensus as t

OUT = t.ROOT / "results/t1802"
FILES = ("consensus.tsv", "counts.csv", "checks.csv")


def run(dl):
    base = dl / "t1802_consensus"
    hashes = []
    for seed in range(5):
        folder = base / f"replay_{seed}" if seed else base
        code = subprocess.run(
            [sys.executable, "-B", "-s", str(Path(t.__file__)), "build", str(folder), "--dl", str(dl)],
            env=dict(os.environ, PYTHONHASHSEED=str(seed))).returncode
        print(f"seed {seed} exit {code}")
        if code:
            return code
        hashes.append([sha256((folder / f).read_bytes()).hexdigest() for f in FILES])
    for f in ("counts.csv", "checks.csv"):
        (OUT / f).write_bytes((base / f).read_bytes())
    lines = ["seed,file,sha256,same_as_seed_0"]
    for seed, row in enumerate(hashes):
        lines += [f"{seed},{f},{h},{int(h == hashes[0][i])}" for i, (f, h) in enumerate(zip(FILES, row))]
    (OUT / "replay.csv").write_text("\n".join(lines) + "\n")
    same = all(row == hashes[0] for row in hashes)
    print("identical" if same else "different")
    return 0 if same else 1


def scan(dl):
    readings, _ = t.load(dl)
    rows = (dl / "t1802_consensus/consensus.tsv").read_text().splitlines()[1:]
    words = {w for r in rows if len(w := r.split("\t")[5]) >= 4}
    texts = {sep.join(line[0]) for lines in readings.values() for line in lines.values()
             if len(line[0]) > 1 for sep in (" ", ".")}
    hits = lines_found = files = 0
    for path in sorted(OUT.iterdir()):
        body = path.read_text()
        files += 1
        found = sorted(words & set(re.findall("[A-Za-z]+", body)))
        hits += len(found)
        lines_found += sum(x in body for x in texts if len(x) >= 8)
        if found:
            print(path.name, "words", len(found), " ".join(found))
    print(f"files {files}, locus lines {lines_found}, consensus words {hits}")
    return 1 if hits or lines_found else 0


if __name__ == "__main__":
    mode, dl = sys.argv[1], Path(sys.argv[2])
    sys.exit(run(dl) if mode == "run" else scan(dl))
