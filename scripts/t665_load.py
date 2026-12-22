"""Write T652's admitted text blocks as strings of line openings, outside the repository."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t652_power as t652


def blind(s):
    return s[:2] + "".join(sorted(s[2:-1])) + s[-1:] if len(s) > 4 else s


def openings(groups):
    return ["".join(line[0] for _, line in block) for block in groups if block]


def main(repo, dl, out, hide):
    with redirect_stdout(StringIO()) as log:
        accepted = t652.screen(repo, dl, None)
    if log.getvalue() != (t652.ROOT / "candidates.md").read_text():
        raise ValueError("T652 selection differs from the frozen record")
    data = {}
    for key, groups in accepted.items():
        blocks = openings(groups)
        if hide:
            blocks = [blind(s) for s in blocks]
        data[key] = {"later": len(t652.blind(groups, None)),
                     "first": sum(first for block in groups for first, _ in block),
                     "blocks": blocks}
    out.write_text(json.dumps(data))
    print(f"{len(data)} manuscripts, {'blind' if hide else 'observed order'}, written to {out}")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[4]), Path(sys.argv[5]), "--blind" in sys.argv)
