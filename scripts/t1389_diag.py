import sys, re
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t130_133 as z
import t138_141 as t
repo = Path(sys.argv[1])
for tag in ("committed", "deleted"):
    if tag == "deleted":
        src = Path(z.__file__).read_text()
    Z = z.zl_lines(repo) if tag == "committed" else None
    if Z is None:
        # same loader with brace letters deleted
        import re as _re
        orig = _re.sub
        def patched(p, r, s, *a, **k):
            if p == r"\{([^}]*)\}": return orig(r"\{[^}]*\}", "", s, *a, **k)
            return orig(p, r, s, *a, **k)
        z.re.sub = patched
        Z = z.zl_lines(repo)
        z.re.sub = orig
    for L in "AB":
        n, r, m, q, p = t.finalis([[l[-1][-1] for l in par] for par in t.paragraphs(Z, L)])
        print(tag, L, n, f"{r:.1%} {m:.1%} {q:.2f} {p:.3f}")
