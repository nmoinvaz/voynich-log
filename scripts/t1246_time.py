"""Time T851's load step and one synthetic trial without printing results."""
from pathlib import Path
import sys
import time

tree, repo = Path(sys.argv[5]).resolve(), Path(sys.argv[1])
sys.path.insert(0, str(tree / "scripts"))
start = time.perf_counter()
import t851_gate as gate

mobile = gate.prepare(repo)[0]
loaded = time.perf_counter()
pages, groups, blocks = gate.design(mobile)
gate.assign(len(pages), groups, blocks, gate.rng(0, 1, 0), 0)
gate.uniform(len(pages), groups, 999, gate.rng(0, 1, 1))
done = time.perf_counter()
print(f"load {loaded - start:.3f} s, one trial {done - loaded:.4f} s")
print("modules:", *sorted(Path(m.__file__).name for m in list(sys.modules.values())
                          if str(getattr(m, "__file__", "")).startswith(str(tree))))
