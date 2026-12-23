"""List the script modules T654 reaches by import. Usage, from the repo root: no arguments."""
import re
from pathlib import Path

IMPORT = re.compile(r"^\s*(?:from\s+(\w+)\s+import|import\s+([\w ,]+))", re.M)

seen, todo = set(), ["t654_endpoints"]
while todo:
    name = todo.pop()
    path = Path("scripts") / f"{name}.py"
    if name in seen or not path.exists():
        continue
    seen.add(name)
    for found in IMPORT.finditer(path.read_text(encoding="utf-8")):
        if found[1]:
            todo.append(found[1])
        else:
            todo += [x.split()[0] for x in found[2].split(",") if x.strip()]
print(len(seen), " ".join(sorted(seen)))
