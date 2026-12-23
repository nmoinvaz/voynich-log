"""Times T801's imports and one loader. Prints no result. Usage: t1233_time.py SCRIPTS REPO BIBLES DL"""
import sys
import time
from pathlib import Path
from unittest import mock

sys.modules["numpy"] = mock.MagicMock()
scripts, repo, bibles, dl = sys.argv[1:5]
sys.path.insert(0, scripts)
sys.argv = [sys.argv[0], repo, bibles, scripts, dl, "/nonexistent", "audit"]
t0 = time.time()
import t385_common  # noqa: E402
import t625_cycle, t658_pairs, t658_screen, t705_break, t707_position, t760_heads, t767_head, t774_jump, t775_q, t794_paragraphs  # noqa: E401,E402,F401
t1 = time.time()
t385_common.paragraphs(Path(repo).resolve() / "voynich_20261028/data/IT2a-n.txt")
print(f"imports {t1 - t0:.2f} s, one loader {time.time() - t1:.2f} s")
