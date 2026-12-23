"""Exploratory, after the counts: the reviewed loader and fit functions, under both brace readings.
Usage: t1410_crosscheck.py REPO DL WORKDIR"""
import sys
import types
from pathlib import Path

repo, dl, work = (Path(a) for a in sys.argv[1:4])
here = Path(__file__).parent
sys.path.insert(0, str(here))
sys.argv = [sys.argv[0], str(repo), str(dl / "bible"), str(work), str(dl)]
import t084_085_zipf_heaps as t  # noqa: E402
import vx  # noqa: E402

keep = 't = re.sub(r"\\{([^}]*)\\}", r"\\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")'
drop = 't = re.sub(r"<[^>]*>|\\{[^}]*\\}", "", t).replace(",", ".")'
source = (here / "vx.py").read_text(encoding="utf-8")
assert source.count(keep) == 1
logged = types.ModuleType("vx_logged")
logged.__file__ = str(here / "vx.py")
exec(compile(source.replace(keep, drop), "vx_logged", "exec"), logged.__dict__)
for name, m in (("committed", vx), ("logged", logged)):
    m.setup(repo, dl)
    for lang in "AB":
        w = m.voynich(lang)
        print(f"loader={name} lang={lang} tokens={len(w)} zipf={t.zipf(w):.6f} heaps={t.heaps(w):.6f}")
