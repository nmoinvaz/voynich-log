"""List the repository modules T748 imports, directly or indirectly. Parses, never imports."""
import ast
import pathlib

folder = pathlib.Path(__file__).resolve().parent
seen, queue = set(), ["t748_marks"]
while queue:
    name = queue.pop()
    path = folder / f"{name}.py"
    if name in seen or not path.exists():
        continue
    seen.add(name)
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            queue += [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            queue.append(node.module)
print(len(seen), " ".join(sorted(seen)))
