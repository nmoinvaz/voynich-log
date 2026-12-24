"""Print the rank and Spearman code of each script the issue lists. Usage: t1598_defs.py"""
import ast, pathlib, re

NAMES = """scan t066_stream t177_183 t247_huffman t299_nest t300_nest2 t305_seriate t384_memorized t392_cv_language
t432_zodiac_count t439b_paragraph_end_mass t441d_brevity t487_sweep t498_sheet_mutate t534_spelling_change
t563_inner_lift_rerun t571_y_to_q t600_practice_hand t614_practice_perm t702_rho t708_glance t712_quires t716_room
t745_exchange t761_trend t765_len t843_menzerath t938_run""".split()

for n in NAMES:
    path = pathlib.Path("scripts") / f"{n}.py"
    src = path.read_text()
    print(f"\n######## {path}")
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, (ast.FunctionDef, ast.Lambda)):
            name = getattr(node, "name", "<lambda>")
            if re.search(r"rank|spearman|^rho", name, re.I):
                print(f"--- {name} line {node.lineno}")
                print(ast.get_source_segment(src, node))
    for i, line in enumerate(src.splitlines(), 1):
        if re.match(r"(from|import) ", line) or re.search(r"spearman\(|ranks?\(|correlation|rankdata|argsort", line):
            print(f"  L{i}: {line.strip()[:170]}")
