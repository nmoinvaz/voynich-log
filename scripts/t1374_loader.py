#!/usr/bin/env python3
"""Cross-check, run after the blind counts: the reviewed loader and T146 function against this recount.

Usage: t1374_loader.py REPO BIBLES WORK DL, the order the reviewed scripts read at import."""
import contextlib
import io
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1374_recount as own  # noqa: E402

KEEP = 't = re.sub(r"\\{([^}]*)\\}", r"\\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")'
DROP = 't = re.sub(r"<[^>]*>|\\{[^}]*\\}", "", t).replace(",", ".")'


def main():
    repo, dl = Path(sys.argv[1]), Path(sys.argv[4])
    import vx
    vx.setup(repo, dl)
    import t093_094_145_146_148 as reviewed
    import t130_133
    source = Path(t130_133.__file__).read_text(encoding="utf-8")
    assert source.count(KEEP) == 1
    committed = t130_133.zl_lines
    logged = {"__file__": t130_133.__file__, "__name__": "t130_133_logged"}
    exec(compile(source.replace(KEEP, DROP), "t130_133_logged", "exec"), logged)

    for name, loader in (("reviewed_logged", logged["zl_lines"]), ("reviewed_committed", committed)):
        theirs = [(lang, ["".join(w) for w in words], end)
                  for lang, _, words, _, end in loader(repo) if lang in ("A", "B")]
        mine = list(own.lines({**own.PRIMARY, **own.READINGS[name]}))
        reviewed.zl_lines = loader
        with contextlib.redirect_stdout(io.StringIO()):
            am, base, n, m = reviewed.t146()
        ours = own.count(own.READINGS[name])
        print(f"{name}: {len(theirs)} reviewed lines, {len(mine)} recount lines, "
              f"identical {theirs == mine}")
        print(f"  t146 {am!r} {base!r} {n} {m}; recount {ours['am']['share']!r} "
              f"{ours['ol_or']['share']!r} {ours['am']['stems']} {ours['ol_or']['stems']}")


if __name__ == "__main__":
    main()
