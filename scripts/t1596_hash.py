"""Check each cached file against the sha256 the T748 record holds, showing none of that record."""
import hashlib
import pathlib
import re
import sys

root, dl = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
record = (root / "results/t748/sources.md").read_text(encoding="utf-8").splitlines()
files = sorted((dl / "t748_zl").iterdir()) + [dl / "ivtff" / n for n in ("ZL3b-n.txt", "GC2a-n.txt")]
found = set()
print("file,bytes,sha256,recorded,name_on_same_line")
for path in files:
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    lines = [line for line in record if digest in line.lower()]
    found |= {digest} if lines else set()
    named = any(path.name in line for line in lines)
    print(f"{path.name},{len(data)},{digest},{'yes' if lines else 'no'},{'yes' if named else 'no'}")
recorded = {h.lower() for line in record for h in re.findall(r"\b[0-9a-fA-F]{64}\b", line)}
print(f"# hashes in the record: {len(recorded)}, without a checked file: {len(recorded - found)}")
