import sys
from pathlib import Path
H = str(Path.home() / "Source")
sys.argv = ["x", ".", H + "/voynich-log/dl/bible", "/private/tmp/claude-501", H + "/voynich-log/dl", "voynich_20261028/data/ZL3b-n.txt", "/dev/null"]
