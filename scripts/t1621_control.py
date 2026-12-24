"""T1621 positive control: Dioscorides without footnotes, poured into the herbal layout as T373 did.
Usage: t1621_control.py REPO DL SCRATCH OUT.txt"""
import ast, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1621_lib as lib  # noqa: E402

repo, dl, scratch, out = (Path(a).resolve() for a in sys.argv[1:5])
with lib.argv(repo, dl / "bible", scratch, dl):
    import mx, t153_odd, t373_herbal_names as t373  # noqa: E401,E402


def strip_notes_fn():
    tree = ast.parse((lib.HERE / "t1402_wrap.py").read_text(encoding="utf-8"))
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "strip_notes")
    env = {}
    exec("import re\n" + ast.unparse(fn), env)
    return env["strip_notes"]


bare = scratch / "bare/dioscorides/dioscorides.xml"
bare.parent.mkdir(parents=True, exist_ok=True)
bare.write_text(strip_notes_fn()((dl / "dioscorides/dioscorides.xml").read_text(encoding="utf-8")), encoding="utf-8")
chapters = t153_odd.dioscorides(scratch / "bare")
words = [w for c in chapters for w in c]
score = t153_odd.odd_scores(words)
cut = sorted(score(w) for w in words)[int(.95 * len(words))]

mx.setup(repo, dl)
poured = t373.pour(t373.voynich_pages(repo), [c for c in chapters if len(c) >= 40])
pages = [[int(score(p[0][0]) >= cut) for p in paras] for _, paras in poured if len(paras) >= 2]
r = lib.test(pages)
passed = r["stat"] > 0 and r["p"] < .01
text = "\n".join([
    f"chapters {len(chapters)}; words {len(words)}; chapters of 40 words or more {sum(len(c) >= 40 for c in chapters)}",
    f"poured pages {len(poured)}; with two or more paragraphs {len(pages)}; cut {cut:.4f} bits per glyph",
    "", lib.HEAD, lib.line("Dioscorides poured", r), lib.line("same, literal reading", lib.test(pages, False)),
    "", f"Control {'passes' if passed else 'FAILS'} (needs a positive difference and p < .01).", ""])
out.write_text(text, encoding="utf-8"); print(text)
