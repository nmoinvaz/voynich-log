"""Build V1: ZL3b with every bracketed group outside comment lines read at its second branch."""
import hashlib
import re
from pathlib import Path

V0_SHA = "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"
V1_SHA = "3258d9176bf04dc1b1d8b3f7d25df39bba3f128e95336c0830ac0e03ba71e3e8"
IT2A_SHA = "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"
GC2A_SHA = "b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f"
GROUPS = 817
GROUP = re.compile(rb"\[([^\[\]:]*):([^\[\]]*)\]")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def build(source):
    data = Path(source).read_bytes()
    if sha(data) != V0_SHA:
        raise SystemExit("V0 digest differs")
    out, count = [], 0
    for line in data.split(b"\n"):
        if not line.startswith(b"#"):
            line, n = GROUP.subn(lambda m: m[2].split(b":")[0], line)
            count += n
            if b"[" in line or b"]" in line:
                raise SystemExit("bracket left on a data line")
        out.append(line)
    result = b"\n".join(out)
    if count != GROUPS or sha(result) != V1_SHA:
        raise SystemExit(f"V1 differs: {count} groups, sha256 {sha(result)}")
    return result, count
