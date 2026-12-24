"""Run each listed script's own rank function on a tied vector, without running the script.
Standard library only, so functions built on numpy are left to reading. Writes results/t1598/ties.txt.
Usage: t1598_ties.py"""
import ast, math, pathlib, statistics

# script -> the function that turns values into ranks
FUNCS = {
    "t063_two_processes": "rank", "t177_183": "ranks", "t247_huffman": "ranks", "t432_zodiac_count": "ranks",
    "t441d_brevity": "ranks", "t534_spelling_change": "rank", "t563_inner_lift_rerun": "ranks", "t571_y_to_q": "ranks",
    "t600_practice_hand": "ranks", "t614_practice_perm": "rho_of", "t712_quires": "ranks", "t761_trend": "ranks",
}
TIED = [5, 3, 5, 9]
UNTIED = [5, 3, 7, 9]


def load(script, name):
    tree = ast.parse(pathlib.Path("scripts", f"{script}.py").read_text())
    node = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name)
    space = {"math": math, "statistics": statistics, "MUTATE": None}
    exec(compile(ast.Module([node], []), script, "exec"), space)
    return space[name]


def ranks_of(script, name, v):
    f = load(script, name)
    return f(v) if name == "rho_of" else list(f(v))


def average(v):
    s = sorted(v)
    return [s.index(x) + (s.count(x) - 1) / 2 for x in v]


out = []
for script, name in FUNCS.items():
    got = ranks_of(script, name, TIED)
    if name == "rho_of":
        # it returns the correlation of position with value
        want = statistics.correlation(range(len(TIED)), average(TIED))
        first = statistics.correlation(range(len(TIED)), [1, 0, 2, 3])
        kind = "average" if math.isclose(got, want) else "position" if math.isclose(got, first) else "other"
    else:
        base = average(TIED)
        shift = got[0] - base[0]
        kind = "average" if all(math.isclose(g - b, shift) for g, b in zip(got, base)) else "position"
    out.append(f"{script}.{name} {TIED} -> {got} : {kind}; {UNTIED} -> {ranks_of(script, name, UNTIED)}")
text = "\n".join(out) + "\n"
pathlib.Path("results/t1598/ties.txt").write_text(text)
print(text)
